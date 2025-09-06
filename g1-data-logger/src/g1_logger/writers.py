from mcap.writer import Writer
from mcap.records import Schema, Channel, Message
import os
import logging


class McapSink:
    def __init__(self, path: str, use_zstd: bool = True, chunk_size: int = 16 * 1024 * 1024):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self._path = path
        self._fh = open(path, "wb")
        # Note: compression/chunk options depend on mcap version; defaults are fine for now.
        self._writer = Writer(self._fh)
        self._schemas = {}
        self._channels = {}
        self._closed = False
        self._logger = logging.getLogger(__name__)
        # Write MCAP header magic and header record
        try:
            # Prefer keyword args; fall back to positional for older APIs
            try:
                self._writer.start(profile="", library="g1-data-logger")
            except TypeError:
                self._writer.start("", "g1-data-logger")
        except Exception as exc:
            self._logger.warning("MCAP writer.start() failed: %s", exc)

    def _ensure(self, name: str, encoding: str, schema_bytes: bytes):
        # For JSON payloads we typically publish schema-less (schema_id=0)
        if name not in self._channels:
            ch_id = self._writer.register_channel(f"/{name}", encoding, 0)
            self._channels[name] = ch_id

    def write_json(self, topic_name: str, t_ns: int, json_bytes: bytes):
        if self._closed:
            self._logger.warning("Attempted to write to MCAP after close; ignoring write for topic '%s'", topic_name)
            return
        try:
            self._ensure(topic_name, "json", b"")
            self._writer.add_message(
                self._channels[topic_name],
                t_ns,
                json_bytes,
                t_ns
            )
        except Exception as exc:
            self._logger.error("MCAP write_json failed for topic '%s': %s", topic_name, exc)
            raise

    def close(self):
        if self._closed:
            return
        try:
            self._logger.info("Finalizing MCAP writer for %s", self._path)
            self._writer.finish()
        finally:
            try:
                # Ensure file handle is closed even if finish() raises
                self._fh.flush()
            except Exception:
                pass
            try:
                self._fh.close()
            finally:
                self._closed = True

        # Validate file header magic to catch corruption early
        try:
            with open(self._path, "rb") as fh:
                header = fh.read(8)
            # MCAP magic bytes: 0x89 'M' 'C' 'A' 'P' '0' '\r' '\n'
            expected = b"\x89MCAP0\r\n"
            if header != expected:
                self._logger.error(
                    "Invalid MCAP header for %s. Expected %s, found %s",
                    self._path,
                    expected.hex(),
                    header.hex(),
                )
            else:
                self._logger.info("MCAP header validated for %s", self._path)
        except Exception as exc:
            self._logger.warning("Could not validate MCAP header for %s: %s", self._path, exc)
