"""
Orchestrator — точка входа Python-сервиса.
Запускает FastAPI-приложение и фоновый воркер очереди тикетов.
"""
import asyncio
import uvicorn
from api.app import create_app
from agents.queue_worker import QueueWorker
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("orchestrator")


async def main() -> None:
    app = create_app()
    worker = QueueWorker()

    config = uvicorn.Config(app, host="0.0.0.0", port=8000, log_level="info")
    server = uvicorn.Server(config)

    logger.info("Запуск оркестратора...")
    await asyncio.gather(
        server.serve(),
        worker.run(),
    )


if __name__ == "__main__":
    asyncio.run(main())
