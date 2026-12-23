import kagglehub
import subprocess
import os
import pandas as pd
import re
from collections import Counter
import matplotlib.pyplot as plt

path = kagglehub.dataset_download("datasnaek/youtube-new")
print("Путь к файлам датасета:", path)

print("\nСодержимое папки:")
for f in os.listdir(path):
    full = os.path.join(path, f)
    if os.path.isfile(full):
        size_mb = os.path.getsize(full) / (1024 * 1024)
        print(f"  {f}  ({size_mb:.2f} MB)")

input("\nНажмите любую клавишу, чтобы продолжить...")
subprocess.run('cls', shell=True)

csv_path = os.path.join(path, "USvideos.csv")
df = pd.read_csv(csv_path, encoding='latin-1') 

print("Размер таблицы:", df.shape)
print("\nКолонки:")
for c in df.columns.tolist():
    print(c)
    
input("\nНажмите любую клавишу, чтобы продолжить...")
subprocess.run('cls', shell=True)

df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
df['hour'] = df['publish_time'].dt.hour

print("Пропуски:")
print(df[['title', 'views', 'likes', 'comment_count', 'publish_time']].isna().sum())

df = df.dropna(subset=['title', 'views', 'comment_count', 'publish_time']).reset_index(drop=True)
print("\nПосле очистки:", df.shape)

input("\nНажмите любую клавишу, чтобы продолжить...")
subprocess.run('cls', shell=True)

threshold = df['views'].quantile(0.90)
top_videos = df[df['views'] >= threshold]
print(f"Порог топ-10% по просмотрам: {threshold:.0f}, видео: {len(top_videos)}")

input("\nНажмите любую клавишу, чтобы продолжить...")
subprocess.run('cls', shell=True)

stop_words = {
    'the','a','an','and','or','but','in','on','at','to','for','of','with',
    'by','is','are','was','were','be','been','this','that','it','its','as',
    'from','how','why','what','show','new','you','your','we','our','will',
    'can','not','has','have','had','do','does','if','about','into','than',
    'then','they','their','there','when','who','which','more','also','my',
    'me','i','im','just','get','got','one','like','official','video'
}

words = []
for title in top_videos['title']:
    tokens = re.findall(r"[a-zA-Z']+", str(title).lower())
    words.extend(w for w in tokens if w not in stop_words and len(w) > 2)

word_freq = Counter(words)
print("\nТоп-20 слов в заголовках популярных видео:")
for word, count in word_freq.most_common(20):
    print(f"  {word}: {count}")

input("\nНажмите любую клавишу, чтобы продолжить...")
subprocess.run('cls', shell=True)

avg_by_hour = df.groupby('hour')['views'].mean()
median_by_hour = df.groupby('hour')['views'].median()
count_by_hour = df.groupby('hour').size()

summary = pd.DataFrame({
    'avg_views': avg_by_hour,
    'median_views': median_by_hour,
    'videos_count': count_by_hour,
}).sort_values('avg_views', ascending=False)

print("Топ-5 часов по средним просмотрам:")
print(summary.head())

input("\nНажмите любую клавишу, чтобы продолжить...")
subprocess.run('cls', shell=True)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].bar(avg_by_hour.index, avg_by_hour.values, color='steelblue')
axes[0].set_title('Средние просмотры по часу публикации')
axes[0].set_xlabel('Час (0–23)')
axes[0].set_ylabel('Средние просмотры')
axes[0].set_xticks(range(24))

axes[1].bar(count_by_hour.index, count_by_hour.values, color='coral')
axes[1].set_title('Количество видео по часу публикации')
axes[1].set_xlabel('Час (0–23)')
axes[1].set_ylabel('Число видео')
axes[1].set_xticks(range(24))
plt.tight_layout()
plt.show()