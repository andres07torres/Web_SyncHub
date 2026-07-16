import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from main import process_github_event


def make_payload(action="closed", merged=True, branch="main"):
    return {
        "action": action,
        "pull_request": {
            "merged": merged,
            "title": "Test PR",
            "html_url": "https://github.com/test/repo/pull/1",
            "user": {"login": "testuser"},
            "base": {"ref": branch},
            "number": 1,
        },
        "repository": {"name": "test-repo"},
    }


@pytest.mark.asyncio
async def test_merge_a_main_envia_notificacion():
    payload = make_payload(branch="main")
    with patch("main.httpx.AsyncClient") as mock_client:
        mock_instance = AsyncMock()
        mock_client.return_value.__aenter__.return_value = mock_instance
        mock_instance.post.return_value = MagicMock(raise_for_status=lambda: None)

        await process_github_event(payload)

        mock_instance.post.assert_awaited_once()


@pytest.mark.asyncio
async def test_merge_a_pruebas_envia_notificacion():
    payload = make_payload(branch="pruebas")
    with patch("main.httpx.AsyncClient") as mock_client:
        mock_instance = AsyncMock()
        mock_client.return_value.__aenter__.return_value = mock_instance
        mock_instance.post.return_value = MagicMock(raise_for_status=lambda: None)

        await process_github_event(payload)

        mock_instance.post.assert_awaited_once()


@pytest.mark.asyncio
async def test_merge_a_master_envia_notificacion():
    payload = make_payload(branch="master")
    with patch("main.httpx.AsyncClient") as mock_client:
        mock_instance = AsyncMock()
        mock_client.return_value.__aenter__.return_value = mock_instance
        mock_instance.post.return_value = MagicMock(raise_for_status=lambda: None)

        await process_github_event(payload)

        mock_instance.post.assert_awaited_once()


@pytest.mark.asyncio
async def test_merge_a_otra_rama_no_envia():
    payload = make_payload(branch="develop")
    with patch("main.httpx.AsyncClient") as mock_client:
        mock_instance = AsyncMock()
        mock_client.return_value.__aenter__.return_value = mock_instance

        await process_github_event(payload)

        mock_instance.post.assert_not_awaited()


@pytest.mark.asyncio
async def test_pr_no_fusionado_no_envia():
    payload = make_payload(merged=False)
    with patch("main.httpx.AsyncClient") as mock_client:
        mock_instance = AsyncMock()
        mock_client.return_value.__aenter__.return_value = mock_instance

        await process_github_event(payload)

        mock_instance.post.assert_not_awaited()


@pytest.mark.asyncio
async def test_accion_no_closed_no_envia():
    payload = make_payload(action="opened")
    with patch("main.httpx.AsyncClient") as mock_client:
        mock_instance = AsyncMock()
        mock_client.return_value.__aenter__.return_value = mock_instance

        await process_github_event(payload)

        mock_instance.post.assert_not_awaited()
