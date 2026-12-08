
import logging
try:
    from neo4j import GraphDatabase
    from neo4j.exceptions import Neo4jError
except ImportError:
    GraphDatabase = None
    class Neo4jError(Exception):
        pass

from config import NEO4J_CONFIG


logger = logging.getLogger(__name__)


class Neo4jConnection:
    """
    Pengelola koneksi Neo4j untuk TuturIn.

    Tanggung jawab:
    - Membuat Neo4j Driver.
    - Memverifikasi konektivitas database.
    - Menyediakan session database.
    - Mengelola lifecycle driver.
    """

    def __init__(self):
        self._driver = None
        self._database = NEO4J_CONFIG.database

        self._initialize_driver()

    def _initialize_driver(self):
        """Menginisialisasi Neo4j Driver."""
        if GraphDatabase is None:
            raise RuntimeError(
                "Paket neo4j belum terpasang. Jalankan: pip install -r requirements.txt"
            )
        if not NEO4J_CONFIG.password:
            raise ValueError(
                "NEO4J_PASSWORD belum ditetapkan. Atur di lingkungan atau file .env."
            )
        try:
            self._driver = GraphDatabase.driver(
                NEO4J_CONFIG.uri,
                auth=(
                    NEO4J_CONFIG.username,
                    NEO4J_CONFIG.password
                )
            )

            logger.info(
                "Neo4j driver berhasil diinisialisasi."
            )

        except (Neo4jError, ValueError) as exc:
            logger.exception(
                "Gagal menginisialisasi Neo4j driver."
            )

            raise ConnectionError(
                "Inisialisasi koneksi Neo4j gagal."
            ) from exc

    def verify_connection(self) -> bool:
        """Memverifikasi konektivitas Neo4j."""

        if self._driver is None:
            raise ConnectionError(
                "Neo4j driver tidak tersedia."
            )

        try:
            self._driver.verify_connectivity()

            logger.info(
                "Koneksi Neo4j berhasil diverifikasi."
            )

            return True

        except Neo4jError as exc:
            logger.exception(
                "Verifikasi koneksi Neo4j gagal."
            )

            raise ConnectionError(
                "Database Neo4j tidak dapat diakses."
            ) from exc

    def session(self):
        """
        Membuat session pada database yang dikonfigurasi.

        Gunakan:
            with connection.session() as session:
                ...
        """

        if self._driver is None:
            raise ConnectionError(
                "Neo4j driver sudah ditutup."
            )

        return self._driver.session(
            database=self._database
        )

    def close(self):
        """Menutup driver dengan aman."""

        if self._driver is not None:
            self._driver.close()
            self._driver = None

            logger.info(
                "Koneksi Neo4j berhasil ditutup."
            )

    def __enter__(self):
        self.verify_connection()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False
