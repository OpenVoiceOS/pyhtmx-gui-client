# SUGGESTIONS — pyhtmx-gui-client

## Evidence-Based Proposals

Each proposal cites source code locations per AGENTS.md requirements.

---

### 1. Add End-to-End Tests

**Evidence**: No E2E test directory in the repo

**Proposal**: Add E2E tests using Playwright or Selenium to verify browser interactions. Tests should cover:
- Page rendering
- SSE connection
- HTMX form submissions

**Impact**: Improved reliability, catch regressions in browser interactions.

---

### 2. Make Session Timeout Configurable

**Evidence**: `src/pyhtmx_gui/event_sender.py` — hardcoded 30-second timeout

```python
# _check_disconnected daemon cleans up sessions that stop pings after 30 s
```

**Proposal**: Make the session timeout configurable via `mycroft.conf`.

**Impact**: Flexibility for different deployment scenarios.

---

### 3. Add Async I/O for Database Operations

**Evidence**: Current implementation uses synchronous file I/O

**Proposal**: Use `asyncio` and `aiofiles` for non-blocking I/O operations.

**Impact**: Better performance under load.

---

### 4. Add CORS Configuration

**Evidence**: No CORS handling in `src/pyhtmx_gui/app.py`

**Proposal**: Add CORS middleware configuration for cross-origin requests.

**Impact**: Enable integration with external applications.

---

### 5. Mobile App Integration

**Evidence**: Browser-only interface

**Proposal**: Consider adding PWA (Progressive Web App) support or a simple REST API for mobile app integration.

**Impact**: Better mobile experience, potential mobile companion app.

---

## Prioritization

| Priority | Proposal | Effort |
|:---------|:---------|:-------|
| HIGH | 1. Add E2E tests | High |
| MEDIUM | 2. Configurable session timeout | Low |
| MEDIUM | 3. Async I/O | Medium |
| LOW | 4. CORS configuration | Low |
| LOW | 5. Mobile app integration | High |

---

## See Also

- [QUICK FACTS](QUICK_FACTS.md)
- [FAQ](FAQ.md)
- [AUDIT](AUDIT.md)
- [docs/index.md](docs/index.md)
