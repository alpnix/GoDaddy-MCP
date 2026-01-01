from mcp.server.fastmcp import FastMCP
import asyncio
from typing import Any, Dict, List

import httpx
from config import Config

# Initialize FastMCP server
mcp = FastMCP("GoDaddyMCP")    


async def _fetch_domain_availability(
    *,
    domain: str,
    client: httpx.AsyncClient,
    base_url: str,
    headers: Dict[str, str],
) -> Dict[str, Any]:
    r = await client.get(
        f"{base_url}/domains/available",
        params={"domain": domain, "checkType": "FAST", "forTransfer": "false"},
        headers=headers,
    )
    r.raise_for_status()
    data: Dict[str, Any] = r.json()

    # Convert price from micro-units to standard currency (divide by 1,000,000)
    if isinstance(data.get("price"), (int, float)):
        data["price_micro"] = data["price"]  # Keep original for reference
        data["price"] = data["price"] / 1_000_000  # Convert to actual USD

    return {
        "domain": domain,
        "available": data.get("available", None),
        "price": data.get("price", None),
        "raw": data,
    }


@mcp.tool()
async def check_domains_availability(domains: List[str]) -> Dict[str, Any]:
    """
    Check if multiple domains are available for purchase concurrently.

    Args:
        domains (List[str]): Domain names to check.

    Returns:
        Dict[str, Any]: Batch results keyed by domain. Includes per-domain errors (if any).
    """
    config = Config()
    base_url = config.base_url
    headers = {
        "Authorization": config.auth_header,
        "Content-Type": "application/json",
    }

    # Defensive cleanup: LLMs sometimes send duplicates / whitespace.
    cleaned = [d.strip() for d in domains if isinstance(d, str) and d.strip()]
    unique_domains = list(dict.fromkeys(cleaned))

    timeout = httpx.Timeout(20.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        tasks = [
            _fetch_domain_availability(
                domain=domain, client=client, base_url=base_url, headers=headers
            )
            for domain in unique_domains
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

    out: Dict[str, Any] = {"results": {}, "errors": {}}
    for domain, item in zip(unique_domains, results, strict=True):
        if isinstance(item, Exception):
            out["errors"][domain] = str(item)
        else:
            out["results"][domain] = item

    return out


@mcp.tool()
async def check_domain_availability(domain: str) -> Dict[str, Any]:
    """
    Backward-compatible single-domain wrapper around `check_domains_availability`.
    """
    batch = await check_domains_availability([domain])
    return batch["results"].get(domain) or {"domain": domain, "error": batch["errors"].get(domain)}


if __name__ == "__main__":
    # Explicitly set transport to stdio for Claude Desktop
    mcp.run(transport="stdio")