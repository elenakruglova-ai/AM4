"""
Test script for GarantClient — validates core API methods.

Only uses safe endpoints (limits, search, document info) to avoid
wasting monthly export quotas.
"""

import io
import sys

# Force UTF-8 output on Windows consoles
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

from garant_client import GarantClient
from garant_client.client import GarantAPIError


def test_get_limits(client: GarantClient) -> None:
    """Test 1: Check API limits endpoint."""
    print("=" * 60)
    print("TEST 1: get_limits()")
    print("=" * 60)

    limits = client.get_limits()
    print(f"Response: {len(limits)} limit categories")
    for lim in limits:
        print(f"  - {lim.get('title', 'N/A')}: {lim.get('value', 'N/A')}")

    assert isinstance(limits, list), "Expected list response"
    assert len(limits) > 0, "Expected at least one limit category"
    print("PASSED: get_limits() returned valid limit data.\n")


def test_search(client: GarantClient) -> dict:
    """Test 2: Search for a well-known law (44-FZ).

    Returns the search response for use by subsequent tests.
    """
    print("=" * 60)
    print("TEST 2: search('44-ФЗ')")
    print("=" * 60)

    results = client.search("44-ФЗ")
    print(f"Total pages: {results.get('totalPages', 'N/A')}")

    assert isinstance(results, dict), "Expected dict response"

    # Print first few results if available
    items = results.get("documents", [])
    print(f"Documents on page: {len(items)}")
    for i, item in enumerate(items[:3]):
        name = item.get("name", "N/A")
        topic = item.get("topic", "N/A")
        print(f"  [{i+1}] topic={topic}: {name}")

    print("PASSED: search() returned results.\n")
    return results


def test_get_document_info(client: GarantClient, topic: int) -> None:
    """Test 3: Get document info for a topic found by search."""
    print("=" * 60)
    print(f"TEST 3: get_document_info(topic={topic})")
    print("=" * 60)

    info = client.get_document_info(topic)
    print(f"Document name: {info.get('name', 'N/A')}")
    print(f"Response keys: {list(info.keys())}")

    assert isinstance(info, dict), "Expected dict response"
    print("PASSED: get_document_info() returned valid data.\n")


def main() -> None:
    """Run all tests sequentially."""
    print("\n" + "#" * 60)
    print("# Garant API Client — Integration Tests")
    print("#" * 60 + "\n")

    try:
        client = GarantClient()
        print("Client initialized successfully.\n")
    except Exception as e:
        print(f"FATAL: Could not initialize GarantClient: {e}")
        sys.exit(1)

    passed = 0
    failed = 0

    # Test 1: Limits
    try:
        test_get_limits(client)
        passed += 1
    except (GarantAPIError, AssertionError) as e:
        print(f"FAILED: {e}\n")
        failed += 1

    # Test 2: Search
    topic_id = None
    try:
        results = test_search(client)
        passed += 1
        # Extract a topic ID for the next test
        items = results.get("documents", [])
        if items:
            topic_id = items[0].get("topic")
    except (GarantAPIError, AssertionError) as e:
        print(f"FAILED: {e}\n")
        failed += 1

    # Test 3: Document info (only if search returned a topic)
    if topic_id is not None:
        try:
            test_get_document_info(client, topic_id)
            passed += 1
        except (GarantAPIError, AssertionError) as e:
            print(f"FAILED: {e}\n")
            failed += 1
    else:
        print("SKIPPED: test_get_document_info — no topic_id from search.\n")

    # Summary
    print("=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)

    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
