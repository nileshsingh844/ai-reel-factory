import pytest
from unittest.mock import AsyncMock, patch
from pydantic import ValidationError

from providers.llm_provider import OpenAIProvider
from providers.llm_models import Script
from config.settings import ApiKeySettings

@pytest.fixture
def api_settings() -> ApiKeySettings:
    """Provides a fixture for API key settings."""
    return ApiKeySettings(OPENAI_API_KEY="test_key")

@pytest.fixture
def openai_provider(api_settings: ApiKeySettings) -> OpenAIProvider:
    """Provides a fixture for the OpenAIProvider."""
    return OpenAIProvider(api_settings)

@pytest.mark.asyncio
async def test_generate_script_success(openai_provider: OpenAIProvider):
    """
    Tests successful script generation.
    """
    mock_response_content = {
        "title": "Test Title",
        "scenes": ["Scene 1", "Scene 2"]
    }
    
    # Mock the internal _make_request method to return a valid Script object
    with patch.object(openai_provider, '_make_request', new_callable=AsyncMock) as mock_make_request:
        mock_make_request.return_value = Script(**mock_response_content)
        
        script = await openai_provider.generate_script(topic="Test Topic")
        
        assert isinstance(script, Script)
        assert script.title == "Test Title"
        assert script.scenes == ["Scene 1", "Scene 2"]
        mock_make_request.assert_called_once()

@pytest.mark.asyncio
async def test_generate_script_validation_error(openai_provider: OpenAIProvider):
    """
    Tests that a Pydantic ValidationError is raised for invalid data.
    """
    # Malformed response (missing 'scenes')
    mock_response_content = {"title": "Test Title"}
    
    with patch.object(openai_provider, '_make_request', new_callable=AsyncMock) as mock_make_request:
        # Pydantic models raise validation errors on creation
        mock_make_request.side_effect = ValidationError.from_exception_data(
            title='Script',
            line_errors=[{'loc': ('scenes',), 'type': 'missing'}]
        )
        
        with pytest.raises(ValidationError):
            await openai_provider.generate_script(topic="Test Topic")

@pytest.mark.asyncio
async def test_retry_logic(openai_provider: OpenAIProvider):
    """
    Tests that the retry logic is invoked on HTTP errors.
    """
    with patch.object(openai_provider, 'client', new_callable=AsyncMock) as mock_client:
        # Simulate a server error on the first two calls, then a success
        mock_client.post.side_effect = [
            httpx.HTTPStatusError("Server Error", request=AsyncMock(), response=AsyncMock(status_code=500)),
            httpx.HTTPStatusError("Server Error", request=AsyncMock(), response=AsyncMock(status_code=500)),
            AsyncMock(
                status_code=200,
                json=lambda: {
                    "choices": [{
                        "message": {
                            "content": '{"title": "Success", "scenes": ["It worked"]}'
                        }
                    }]
                }
            )
        ]
        
        script = await openai_provider.generate_script(topic="Test Retry")
        
        assert script.title == "Success"
        assert mock_client.post.call_count == 3
