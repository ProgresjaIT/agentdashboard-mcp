from dataclasses import dataclass, field
import os
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_key: str = field(repr=False)
    toolset: str = 'read'
    allowed_hosts: tuple[str, ...] = ('mcp-agentdashboard:8000','mcp-agentdashboard','localhost:8000','127.0.0.1:8000')

    def __post_init__(self):
        parsed = urlsplit(self.base_url)
        if parsed.scheme not in ('http','https') or not parsed.netloc or parsed.username or parsed.query or parsed.fragment:
            raise ValueError('AD_BASE_URL must be an HTTP(S) base URL without credentials, query or fragment.')
        if not self.api_key or '\r' in self.api_key or '\n' in self.api_key:
            raise ValueError('AD_API_KEY is required.')
        if self.toolset not in ('read','operator','admin'):
            raise ValueError('AD_TOOLSET must be read, operator or admin.')

    @classmethod
    def from_env(cls):
        return cls(os.environ.get('AD_BASE_URL',''), os.environ.get('AD_API_KEY',''),
                   os.environ.get('AD_TOOLSET','read'),
                   tuple(x.strip() for x in os.environ.get('MCP_ALLOWED_HOSTS',','.join(cls.__dataclass_fields__['allowed_hosts'].default)).split(',') if x.strip()))
