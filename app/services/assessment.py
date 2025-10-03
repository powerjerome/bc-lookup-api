"""
Assessment service for BC Assessment API.

This module handles all business logic related to assessment value lookups
with proper error handling, caching, and data validation.
"""

import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from difflib import SequenceMatcher
import pandas as pd

from ..core.config import settings
from ..core.exceptions import (
    AddressNotFoundError,
    CSVFileError,
    DataSourceError,
    ValidationError
)
from ..core.logging import get_logger, log_assessment_lookup, log_data_source_operation
from ..models.schemas import AssessmentValue, FuzzySearchResult


class AssessmentService:
    """Service class for handling assessment value operations."""
    
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)
        self._data: Optional[pd.DataFrame] = None
        self._data_loaded_at: Optional[float] = None
        self._cache: Dict[str, AssessmentValue] = {}
        self._load_data()
    
    def _load_data(self) -> None:
        """Load assessment data from CSV file with error handling."""
        start_time = time.time()
        
        try:
            csv_path = Path(settings.data.csv_file_path)
            
            if not csv_path.exists():
                raise CSVFileError(
                    str(csv_path),
                    f"CSV file not found at {csv_path}"
                )
            
            self.logger.info("Loading assessment data from CSV", file_path=str(csv_path))
            
            # Load CSV with proper error handling
            self._data = pd.read_csv(csv_path)
            
            # Validate required columns
            required_columns = ['address', 'assessment_value']
            missing_columns = set(required_columns) - set(self._data.columns)
            
            if missing_columns:
                raise CSVFileError(
                    str(csv_path),
                    f"Missing required columns: {missing_columns}"
                )
            
            # Clean and validate data
            self._clean_data()
            
            # Cache timestamp
            self._data_loaded_at = time.time()
            
            execution_time = (time.time() - start_time) * 1000
            
            log_data_source_operation(
                operation="load_csv",
                source="csv_file",
                success=True,
                records_count=len(self._data),
                execution_time_ms=execution_time
            )
            
            self.logger.info(
                "Assessment data loaded successfully",
                records_count=len(self._data),
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            
            log_data_source_operation(
                operation="load_csv",
                source="csv_file", 
                success=False,
                execution_time_ms=execution_time,
                error=e
            )
            
            if isinstance(e, CSVFileError):
                raise
            else:
                raise CSVFileError(
                    str(settings.data.csv_file_path),
                    f"Failed to load CSV file: {str(e)}",
                    e
                )
    
    def _clean_data(self) -> None:
        """Clean and validate the loaded data."""
        if self._data is None:
            return
        
        # Remove rows with missing essential data
        initial_count = len(self._data)
        self._data = self._data.dropna(subset=['address', 'assessment_value'])
        
        # Remove invalid assessment values
        self._data = self._data[self._data['assessment_value'] > 0]
        
        # Clean address strings
        self._data['address'] = self._data['address'].str.strip()
        self._data = self._data[self._data['address'] != '']
        
        # Convert assessment value to numeric
        self._data['assessment_value'] = pd.to_numeric(
            self._data['assessment_value'], 
            errors='coerce'
        )
        
        # Remove any rows where conversion failed
        self._data = self._data.dropna(subset=['assessment_value'])
        
        final_count = len(self._data)
        
        if final_count < initial_count:
            self.logger.warning(
                "Data cleaning removed invalid records",
                initial_count=initial_count,
                final_count=final_count,
                removed_count=initial_count - final_count
            )
    
    def _should_reload_data(self) -> bool:
        """Check if data should be reloaded based on cache TTL."""
        if not settings.data.cache_enabled:
            return True
        
        if self._data_loaded_at is None:
            return True
        
        age_seconds = time.time() - self._data_loaded_at
        return age_seconds > settings.data.cache_ttl_seconds
    
    def _ensure_data_loaded(self) -> None:
        """Ensure data is loaded and fresh."""
        if self._data is None or self._should_reload_data():
            self._load_data()
            # Clear cache when data is reloaded
            self._cache.clear()
    
    def _calculate_similarity(self, address1: str, address2: str) -> float:
        """Calculate similarity score between two addresses."""
        return SequenceMatcher(None, address1.lower(), address2.lower()).ratio()
    
    def _get_from_cache(self, address_key: str) -> Optional[AssessmentValue]:
        """Get result from cache if available and cache is enabled."""
        if not settings.data.cache_enabled:
            return None
        
        return self._cache.get(address_key)
    
    def _add_to_cache(self, address_key: str, result: AssessmentValue) -> None:
        """Add result to cache if caching is enabled."""
        if settings.data.cache_enabled:
            self._cache[address_key] = result
    
    async def lookup_exact(self, address: str) -> Optional[AssessmentValue]:
        """
        Perform exact address lookup.
        
        Args:
            address: Address string to search for
            
        Returns:
            AssessmentValue if found, None otherwise
            
        Raises:
            ValidationError: If address is invalid
            DataSourceError: If data source is unavailable
        """
        start_time = time.time()
        
        # Validate input
        if not address or not address.strip():
            raise ValidationError("Address cannot be empty", field="address", value=address)
        
        address = address.strip()
        
        # Check cache first
        cached_result = self._get_from_cache(address.lower())
        if cached_result:
            execution_time = (time.time() - start_time) * 1000
            log_assessment_lookup(
                address=address,
                found=True,
                value=cached_result.assessment_value,
                execution_time_ms=execution_time
            )
            return cached_result
        
        # Ensure data is loaded
        self._ensure_data_loaded()
        
        if self._data is None or self._data.empty:
            raise DataSourceError("Assessment data is not available")
        
        try:
            # Case-insensitive exact match
            matching_rows = self._data[
                self._data['address'].str.lower() == address.lower()
            ]
            
            if not matching_rows.empty:
                row = matching_rows.iloc[0]
                result = AssessmentValue(
                    address=row['address'],
                    assessment_value=float(row['assessment_value']),
                    confidence_score=1.0
                )
                
                # Cache the result
                self._add_to_cache(address.lower(), result)
                
                execution_time = (time.time() - start_time) * 1000
                log_assessment_lookup(
                    address=address,
                    found=True,
                    value=result.assessment_value,
                    execution_time_ms=execution_time
                )
                
                return result
            
            # No exact match found
            execution_time = (time.time() - start_time) * 1000
            log_assessment_lookup(
                address=address,
                found=False,
                execution_time_ms=execution_time
            )
            
            return None
            
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            log_assessment_lookup(
                address=address,
                found=False,
                execution_time_ms=execution_time
            )
            
            self.logger.error(
                "Error during exact address lookup",
                address=address,
                error=str(e),
                execution_time_ms=execution_time
            )
            
            raise DataSourceError(
                f"Error during address lookup: {str(e)}",
                source="assessment_service"
            )
    
    async def lookup_fuzzy(
        self,
        address: str,
        limit: int = 10,
        min_score: float = 0.6
    ) -> List[AssessmentValue]:
        """
        Perform fuzzy address lookup.
        
        Args:
            address: Address string to search for
            limit: Maximum number of results to return
            min_score: Minimum similarity score threshold
            
        Returns:
            List of AssessmentValue results ordered by confidence score
            
        Raises:
            ValidationError: If address is invalid
            DataSourceError: If data source is unavailable
        """
        start_time = time.time()
        
        # Validate input
        if not address or not address.strip():
            raise ValidationError("Address cannot be empty", field="address", value=address)
        
        address = address.strip()
        
        # Ensure data is loaded
        self._ensure_data_loaded()
        
        if self._data is None or self._data.empty:
            raise DataSourceError("Assessment data is not available")
        
        try:
            results = []
            
            # Calculate similarity scores for all addresses
            for _, row in self._data.iterrows():
                score = self._calculate_similarity(address, row['address'])
                
                if score >= min_score:
                    result = AssessmentValue(
                        address=row['address'],
                        assessment_value=float(row['assessment_value']),
                        confidence_score=score
                    )
                    results.append(result)
            
            # Sort by confidence score (descending) and limit results
            results.sort(key=lambda x: x.confidence_score, reverse=True)
            results = results[:limit]
            
            execution_time = (time.time() - start_time) * 1000
            log_assessment_lookup(
                address=address,
                found=len(results) > 0,
                execution_time_ms=execution_time
            )
            
            self.logger.info(
                "Fuzzy address lookup completed",
                address=address,
                results_count=len(results),
                execution_time_ms=execution_time
            )
            
            return results
            
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            
            self.logger.error(
                "Error during fuzzy address lookup",
                address=address,
                error=str(e),
                execution_time_ms=execution_time
            )
            
            raise DataSourceError(
                f"Error during fuzzy address lookup: {str(e)}",
                source="assessment_service"
            )
    
    async def lookup_bulk(
        self,
        addresses: List[str],
        fuzzy_search: bool = False
    ) -> Tuple[List[AssessmentValue], List[str]]:
        """
        Perform bulk address lookup.
        
        Args:
            addresses: List of addresses to lookup
            fuzzy_search: Whether to use fuzzy matching for not found addresses
            
        Returns:
            Tuple of (found_results, not_found_addresses)
            
        Raises:
            ValidationError: If any address is invalid
            DataSourceError: If data source is unavailable
        """
        start_time = time.time()
        
        found_results = []
        not_found = []
        
        for address in addresses:
            try:
                result = await self.lookup_exact(address)
                
                if result:
                    found_results.append(result)
                else:
                    if fuzzy_search:
                        fuzzy_results = await self.lookup_fuzzy(address, limit=1)
                        if fuzzy_results:
                            found_results.append(fuzzy_results[0])
                        else:
                            not_found.append(address)
                    else:
                        not_found.append(address)
                        
            except ValidationError:
                not_found.append(address)
                continue
        
        execution_time = (time.time() - start_time) * 1000
        
        self.logger.info(
            "Bulk address lookup completed",
            total_addresses=len(addresses),
            found_count=len(found_results),
            not_found_count=len(not_found),
            fuzzy_search=fuzzy_search,
            execution_time_ms=execution_time
        )
        
        return found_results, not_found
    
    async def get_statistics(self) -> Dict[str, any]:
        """
        Get statistics about the assessment dataset.
        
        Returns:
            Dictionary with dataset statistics
        """
        self._ensure_data_loaded()
        
        if self._data is None or self._data.empty:
            raise DataSourceError("Assessment data is not available")
        
        stats = {
            "total_records": len(self._data),
            "value_statistics": {
                "min": float(self._data['assessment_value'].min()),
                "max": float(self._data['assessment_value'].max()),
                "mean": float(self._data['assessment_value'].mean()),
                "median": float(self._data['assessment_value'].median())
            },
            "data_loaded_at": self._data_loaded_at
        }
        
        return stats
    
    def health_check(self) -> Dict[str, any]:
        """
        Perform health check on the assessment service.
        
        Returns:
            Dictionary with health status information
        """
        try:
            self._ensure_data_loaded()
            
            if self._data is None or self._data.empty:
                return {
                    "status": "unhealthy",
                    "message": "No assessment data available"
                }
            
            return {
                "status": "healthy",
                "records_count": len(self._data),
                "data_age_seconds": time.time() - (self._data_loaded_at or 0),
                "cache_size": len(self._cache) if settings.data.cache_enabled else 0
            }
            
        except Exception as e:
            return {
                "status": "unhealthy", 
                "message": f"Service error: {str(e)}"
            }


# Global service instance
_assessment_service = None


def get_assessment_service() -> AssessmentService:
    """Get or create the global assessment service instance."""
    global _assessment_service
    
    if _assessment_service is None:
        _assessment_service = AssessmentService()
    
    return _assessment_service


# Export main components
__all__ = [
    "AssessmentService",
    "get_assessment_service"
]