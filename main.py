import shutil
import asyncio
import argparse
import logging
from aiopath import AsyncPath
import aiofiles.os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

async def copy_file(file_path: AsyncPath, output_folder: AsyncPath):
    try:
        extension = file_path.suffix[1:].lower() if file_path.suffix else 'others'
        destination_dir = output_folder / extension
        await destination_dir.mkdir(parents=True, exist_ok=True)
        
        destination_path = destination_dir / file_path.name
        
        await asyncio.to_thread(shutil.copy2, str(file_path), str(destination_path))
        
        logging.info(f"Скопійовано: {file_path.name} -> {destination_dir}")
        
    except Exception as e:
        logging.error(f"Помилка при копіюванні {file_path}: {e}")

async def read_folder(source_folder: AsyncPath, output_folder: AsyncPath):
    tasks = []
    try:
        async for item in source_folder.iterdir():
            if await item.is_dir():
                tasks.append(read_folder(item, output_folder))
            elif await item.is_file():
                tasks.append(copy_file(item, output_folder))
        
        if tasks:
            await asyncio.gather(*tasks)
            
    except Exception as e:
        logging.error(f"Помилка при читанні папки {source_folder}: {e}")

async def main():
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширеннями")
    parser.add_argument("--source", "-s", type=str, required=True, help="Шлях до вихідної папки")
    parser.add_argument("--output", "-o", type=str, default="dist", help="Шлях до цільової папки (дефолт: dist)")
    
    args = parser.parse_args()
    
    source_path = AsyncPath(args.source)
    output_path = AsyncPath(args.output)

    if not await source_path.exists() or not await source_path.is_dir():
        logging.error(f"Вихідна папка '{args.source}' не існує або не є директорією.")
        return

    logging.info(f"Починаємо сортування з {source_path} у {output_path}...")
    await read_folder(source_path, output_path)
    logging.info("Сортування завершено!")

if __name__ == "__main__":
    asyncio.run(main())