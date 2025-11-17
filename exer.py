import argparse
import asyncio
import logging
from pathlib import Path
import aiofiles 
import aiofiles.os
import aiofiles.ospath
import shutil

logging.basicConfig(
    level=logging.INFO,
format='%(asctime)s - %(levelname)s - %(message)s',
filename="file_sorter.log",
filemode="a",
)

async def copy_file(file_path: Path, output_folder: Path) -> None:
    """Асинхронно копіює файл у підпапку за його розширенням."""
    try:
        ext = file_path.suffix.lower().replace(".", "") or "no_extension"
        target_dir = output_folder / ext

        if not await aiofiles.ospath.exists(target_dir):
            await aiofiles.os.mkdir(target_dir)

        target_path = target_dir / file_path.name

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            None, shutil.copy2, file_path, target_path
        )

        logging.info(f"Copied: {file_path} → {target_path}")

    except Exception as e:
        logging.error(f"Error copying file {file_path}: {e}")


async def read_folder(source_folder: Path, output_folder: Path) -> None:
    """Рекурсивно читає всі файли у директорії та копіює їх."""
    try:
        tasks = []

        async for entry in await asyncio.to_thread(list, source_folder.iterdir()):
            path = entry

            if path.is_dir():
                tasks.append(read_folder(path, output_folder))
            elif path.is_file():
                tasks.append(copy_file(path, output_folder))

        await asyncio.gather(*tasks)

    except Exception as e:
        logging.error(f"Error reading folder {source_folder}: {e}")


async def main():
    parser = argparse.ArgumentParser(description="Async file sorter by extension")
    parser.add_argument("source", help="Path to source folder")
    parser.add_argument("output", help="Path to output folder")

    args = parser.parse_args()

    source_folder = Path(args.source)
    output_folder = Path(args.output)

    if not source_folder.exists():
        logging.error("Source folder does not exist.")
        return

    if not output_folder.exists():
        output_folder.mkdir(parents=True)

    await read_folder(source_folder, output_folder)


if __name__ == "__main__":
    asyncio.run(main())
