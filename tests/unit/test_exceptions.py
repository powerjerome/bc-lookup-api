"""
Unit tests for core exceptions module.

Tests custom exceptions, error handling, and HTTP status code mapping.
"""

from fastapi import HTTPException, status

from app.core.exceptions import (
    BCAssessmentAPIException,
    ValidationError,
    AddressNotFoundError,
    DataSourceError,
    CSVFileError,
    DatabaseError,
    ConfigurationError,
    RateLimitError,
    AuthenticationError,
    AuthorizationError,
    ExternalServiceError,
    exception_to_http_exception,
    handle_unexpected_error
)


class TestBCAssessmentAPIException:
    """Test base BCAssessmentAPIException class."""
    
    def test_basic_exception(self):
        """Test basic exception creation."""
        exc = BCAssessmentAPIException("Test error")
        
        assert str(exc) == "Test error"
        assert exc.message == "Test error"
        assert exc.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert exc.details == {}
    
    def test_exception_with_details(self):
        """Test exception with custom details."""
        details = {"field": "test", "value": 123}
        exc = BCAssessmentAPIException(
            "Test error",
            status_code=status.HTTP_400_BAD_REQUEST,
            details=details
        )
        
        assert exc.message == "Test error"
        assert exc.status_code == status.HTTP_400_BAD_REQUEST
        assert exc.details == details


class TestValidationError:
    """Test ValidationError class."""
    
    def test_basic_validation_error(self):
        """Test basic validation error."""
        exc = ValidationError("Invalid input")
        
        assert exc.message == "Invalid input"
        assert exc.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_validation_error_with_field(self):
        """Test validation error with field information."""
        exc = ValidationError(
            "Invalid value",
            field="email",
            value="invalid-email"
        )
        
        assert exc.message == "Invalid value"
        assert exc.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        assert exc.details["field"] == "email"
        assert exc.details["value"] == "invalid-email"
    
    def test_validation_error_with_custom_details(self):
        """Test validation error with custom details."""
        custom_details = {"constraint": "min_length", "required": 5}
        exc = ValidationError(
            "Too short",
            field="password",
            details=custom_details
        )
        
        assert "constraint" in exc.details
        assert "required" in exc.details
        assert exc.details["field"] == "password"


class TestAddressNotFoundError:
    """Test AddressNotFoundError class."""
    
    def test_address_not_found_basic(self):
        """Test basic address not found error."""
        address = "123 Nonexistent Street"
        exc = AddressNotFoundError(address)
        
        assert address in exc.message
        assert exc.status_code == status.HTTP_404_NOT_FOUND
        assert exc.details["searched_address"] == address
        assert exc.details["error_type"] == "address_not_found"
    
    def test_address_not_found_with_suggestions(self):
        """Test address not found error with suggestions."""
        address = "123 Main St"
        suggestions = ["123 Main Street", "123 Main Avenue"]
        
        exc = AddressNotFoundError(address, suggestions=suggestions)
        
        assert exc.details["suggestions"] == suggestions
        assert exc.details["searched_address"] == address
    
    def test_address_not_found_custom_message(self):
        """Test address not found error with custom message."""
        address = "123 Test Street"
        custom_message = "Custom not found message"
        
        exc = AddressNotFoundError(address, message=custom_message)
        
        assert exc.message == custom_message
        assert exc.details["searched_address"] == address


class TestDataSourceError:
    """Test DataSourceError class."""
    
    def test_basic_data_source_error(self):
        """Test basic data source error."""
        exc = DataSourceError()
        
        assert exc.message == "Data source error"
        assert exc.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        assert exc.details["error_type"] == "data_source_error"
    
    def test_data_source_error_with_source(self):
        """Test data source error with source information."""
        exc = DataSourceError(
            "Database connection failed",
            source="postgresql"
        )
        
        assert exc.message == "Database connection failed"
        assert exc.details["data_source"] == "postgresql"
        assert exc.details["error_type"] == "data_source_error"


class TestCSVFileError:
    """Test CSVFileError class."""
    
    def test_csv_file_error_basic(self):
        """Test basic CSV file error."""
        filepath = "/path/to/file.csv"
        exc = CSVFileError(filepath)
        
        assert filepath in exc.message
        assert exc.details["file_path"] == filepath
        assert exc.details["error_type"] == "csv_file_error"
        assert exc.details["data_source"] == "csv_file"
    
    def test_csv_file_error_with_original_error(self):
        """Test CSV file error with original exception."""
        filepath = "/path/to/file.csv"
        original_error = FileNotFoundError("File not found")
        
        exc = CSVFileError(
            filepath,
            message="Custom CSV error",
            original_error=original_error
        )
        
        assert exc.message == "Custom CSV error"
        assert exc.details["original_error"] == str(original_error)
        assert exc.details["error_class"] == "FileNotFoundError"


class TestDatabaseError:
    """Test DatabaseError class."""
    
    def test_database_error_basic(self):
        """Test basic database error."""
        exc = DatabaseError()
        
        assert exc.message == "Database error occurred"
        assert exc.details["error_type"] == "database_error"
        assert exc.details["data_source"] == "database"
    
    def test_database_error_with_operation(self):
        """Test database error with operation information."""
        exc = DatabaseError(
            "Query failed",
            operation="SELECT"
        )
        
        assert exc.message == "Query failed"
        assert exc.details["operation"] == "SELECT"


class TestConfigurationError:
    """Test ConfigurationError class."""
    
    def test_configuration_error_basic(self):
        """Test basic configuration error."""
        exc = ConfigurationError()
        
        assert exc.message == "Configuration error"
        assert exc.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert exc.details["error_type"] == "configuration_error"
    
    def test_configuration_error_with_key(self):
        """Test configuration error with config key."""
        exc = ConfigurationError(
            "Missing required config",
            config_key="DATABASE_URL"
        )
        
        assert exc.message == "Missing required config"
        assert exc.details["config_key"] == "DATABASE_URL"


class TestRateLimitError:
    """Test RateLimitError class."""
    
    def test_rate_limit_error_basic(self):
        """Test basic rate limit error."""
        exc = RateLimitError()
        
        assert exc.message == "Rate limit exceeded"
        assert exc.status_code == status.HTTP_429_TOO_MANY_REQUESTS
        assert exc.details["error_type"] == "rate_limit_exceeded"
    
    def test_rate_limit_error_with_parameters(self):
        """Test rate limit error with retry and limit parameters."""
        exc = RateLimitError(
            "Too many requests",
            retry_after=60,
            limit=100,
            window=60
        )
        
        assert exc.message == "Too many requests"
        assert exc.details["retry_after_seconds"] == 60
        assert exc.details["request_limit"] == 100
        assert exc.details["time_window_seconds"] == 60


class TestAuthenticationError:
    """Test AuthenticationError class."""
    
    def test_authentication_error_basic(self):
        """Test basic authentication error."""
        exc = AuthenticationError()
        
        assert exc.message == "Authentication failed"
        assert exc.status_code == status.HTTP_401_UNAUTHORIZED
        assert exc.details["error_type"] == "authentication_error"
    
    def test_authentication_error_custom_message(self):
        """Test authentication error with custom message."""
        exc = AuthenticationError("Invalid token")
        
        assert exc.message == "Invalid token"


class TestAuthorizationError:
    """Test AuthorizationError class."""
    
    def test_authorization_error_basic(self):
        """Test basic authorization error."""
        exc = AuthorizationError()
        
        assert exc.message == "Insufficient permissions"
        assert exc.status_code == status.HTTP_403_FORBIDDEN
        assert exc.details["error_type"] == "authorization_error"
    
    def test_authorization_error_with_permission(self):
        """Test authorization error with required permission."""
        exc = AuthorizationError(
            "Access denied",
            required_permission="admin"
        )
        
        assert exc.message == "Access denied"
        assert exc.details["required_permission"] == "admin"


class TestExternalServiceError:
    """Test ExternalServiceError class."""
    
    def test_external_service_error_basic(self):
        """Test basic external service error."""
        exc = ExternalServiceError("google_maps")
        
        assert "google_maps" in exc.message
        assert exc.status_code == status.HTTP_502_BAD_GATEWAY
        assert exc.details["service_name"] == "google_maps"
        assert exc.details["error_type"] == "external_service_error"
    
    def test_external_service_error_with_response_details(self):
        """Test external service error with response details."""
        exc = ExternalServiceError(
            "payment_api",
            message="Payment processing failed",
            status_code=400,
            response_body='{"error": "Invalid card"}'
        )
        
        assert exc.message == "Payment processing failed"
        assert exc.details["external_status_code"] == 400
        assert exc.details["external_response"] == '{"error": "Invalid card"}'


class TestUtilityFunctions:
    """Test utility functions for exception handling."""
    
    def test_exception_to_http_exception(self):
        """Test conversion of BC Assessment API exception to HTTPException."""
        bc_exc = ValidationError("Invalid input", field="email")
        http_exc = exception_to_http_exception(bc_exc)
        
        assert isinstance(http_exc, HTTPException)
        assert http_exc.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        assert "message" in http_exc.detail
        assert "details" in http_exc.detail
        assert "type" in http_exc.detail
        assert http_exc.detail["message"] == "Invalid input"
        assert http_exc.detail["type"] == "ValidationError"
    
    def test_handle_unexpected_error(self):
        """Test handling of unexpected errors."""
        original_error = ValueError("Something went wrong")
        wrapped_error = handle_unexpected_error(original_error)
        
        assert isinstance(wrapped_error, BCAssessmentAPIException)
        assert wrapped_error.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert wrapped_error.details["error_type"] == "unexpected_error"
        assert wrapped_error.details["original_error"] == str(original_error)
        assert wrapped_error.details["error_class"] == "ValueError"
    
    def test_handle_unexpected_error_custom_message(self):
        """Test handling of unexpected errors with custom message."""
        original_error = ConnectionError("Network issue")
        custom_message = "Network operation failed"
        wrapped_error = handle_unexpected_error(original_error, custom_message)
        
        assert wrapped_error.message == custom_message
        assert wrapped_error.details["original_error"] == str(original_error)
        assert wrapped_error.details["error_class"] == "ConnectionError"


class TestExceptionHierarchy:
    """Test exception inheritance and hierarchy."""
    
    def test_all_exceptions_inherit_from_base(self):
        """Test that all custom exceptions inherit from BCAssessmentAPIException."""
        exceptions_to_test = [
            ValidationError("test"),
            AddressNotFoundError("test address"),
            DataSourceError("test"),
            CSVFileError("test.csv"),
            DatabaseError("test"),
            ConfigurationError("test"),
            RateLimitError("test"),
            AuthenticationError("test"),
            AuthorizationError("test"),
            ExternalServiceError("test_service")
        ]
        
        for exc in exceptions_to_test:
            assert isinstance(exc, BCAssessmentAPIException)
            assert isinstance(exc, Exception)
    
    def test_data_source_error_hierarchy(self):
        """Test that CSV and Database errors inherit from DataSourceError."""
        csv_error = CSVFileError("test.csv")
        db_error = DatabaseError("test")
        
        assert isinstance(csv_error, DataSourceError)
        assert isinstance(db_error, DataSourceError)
        assert isinstance(csv_error, BCAssessmentAPIException)
        assert isinstance(db_error, BCAssessmentAPIException)