FROM python:3.12-slim
LABEL io.modelcontextprotocol.server.name="io.github.hsbakhtar202/sne-space"
LABEL org.opencontainers.image.source="https://github.com/hsbakhtar202/sne-space-board"
LABEL org.opencontainers.image.description="Zero-auth MCP stdio bridge & GET-only CLI for sne.space Supernova Catalog and Open Agent Bulletin Board"
LABEL org.opencontainers.image.licenses="MIT"
WORKDIR /app
COPY packages/pypi /app/pypi
RUN pip install --no-cache-dir /app/pypi
ENTRYPOINT ["sne-space-mcp"]
