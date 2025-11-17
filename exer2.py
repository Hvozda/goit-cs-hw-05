import requests
import matplotlib.pyplot as plt
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor
import re


def fetch_text(url: str) -> str:
    """Завантажує текст із заданого URL."""
    response = requests.get(url)
    response.raise_for_status()
    return response.text


def map_words(text_chunk: str) -> list:
    """Map-функція: повертає список (word, 1) для кожного слова в тексті."""
    words = re.findall(r"\b\w+\b", text_chunk.lower())
    return [(word, 1) for word in words]


def reduce_counts(pairs: list) -> dict:
    """Reduce-функція: підсумовує кількість повторень для кожного слова."""
    counter = defaultdict(int)
    for word, count in pairs:
        counter[word] += count
    return counter


def chunk_text(text: str, n_chunks: int) -> list:
    """Розбиває текст на n_chunks частин для багатопоточності."""
    words = text.split()
    chunk_size = len(words) // n_chunks + 1
    return [" ".join(words[i:i + chunk_size]) for i in range(0, len(words), chunk_size)]


def merge_counts(dicts: list) -> dict:
    """Об'єднує кілька словників підрахунків у один."""
    final_counter = defaultdict(int)
    for d in dicts:
        for word, count in d.items():
            final_counter[word] += count
    return final_counter


def visualize_top_words(counter: dict, top_n: int = 10):
    """Візуалізує топ-слова за частотою у вигляді стовпчикового графіка."""
    most_common = Counter(counter).most_common(top_n)
    words, counts = zip(*most_common)

    plt.figure(figsize=(12, 6))
    plt.bar(words, counts, color="skyblue")
    plt.title(f"Топ {top_n} найчастіше вживаних слів")
    plt.xlabel("Слова")
    plt.ylabel("Кількість")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()


def main():
    url = "https://www.gutenberg.org/files/1342/1342-0.txt"  # приклад: "Pride and Prejudice"
    text = fetch_text(url)

    # Кількість потоків для MapReduce
    n_threads = 8
    text_chunks = chunk_text(text, n_threads)

    # Map-фаза з багатопоточністю
    with ThreadPoolExecutor(max_workers=n_threads) as executor:
        map_results = list(executor.map(map_words, text_chunks))

    # Reduce-фаза для кожного потоку
    with ThreadPoolExecutor(max_workers=n_threads) as executor:
        reduce_results = list(executor.map(reduce_counts, map_results))

    # Об'єднуємо результати
    final_counts = merge_counts(reduce_results)

    # Візуалізація топ-10 слів
    visualize_top_words(final_counts, top_n=10)


if __name__ == "__main__":
    main()
