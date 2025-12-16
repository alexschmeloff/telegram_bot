# create_model.py

from openai import OpenAI
from groq import Groq
from google import genai
import os


def create_model(used_model, api_key):
    if used_model == "OPENAI":
        client = OpenAI(api_key=api_key)
        model_name = 'gpt-4o-mini'
    elif used_model == "GROQ":
        client = Groq(api_key=api_key)
        model_name = "llama-3.3-70b-versatile"
    else:
        client = genai.Client(api_key=api_key)
        model_name = "gemini-2.5-flash-lite"
       

    DB_SCHEMA = """
    Ты работаешь ТОЛЬКО с PostgreSQL.
    В нашей базе данных есть только две таблицы: videos и video_snapshots.
    У каждого videos есть много video_snapshots, связанных по video_id.

    videos(
     id UUID,
     creator_id UUID,
     video_created_at TIMESTAMP,
     views_count INT,
     likes_count INT,
     comments_count INT,
     reports_count INT,
     created_at TIMESTAMP,
     updated_at TIMESTAMP
    )

    video_snapshots(
     id UUID,
     video_id UUID,
     views_count INT,
     likes_count INT,
     comments_count INT,
     reports_count INT,
     delta_views_count INT,
     delta_likes_count INT,
     delta_comments_count INT,
     delta_reports_count INT,
     created_at TIMESTAMP,
     updated_at TIMESTAMP
    )

    Правила:
    - Генерируй sql-запросы ТОЛЬКО SELECT, никаких INSERT, UPDATE или DELETE
    - Если в вопросе есть новые просмотры/лайки/комментарии/репорты за определённую дату, то фильтруй video_snapshots по created_at этой таблицы, а НЕ по video_created_at из таблицы videos и используй delta_views_count, delta_likes_count, delta_comments_count, delta_reports_count из video_snapshots, они должны быть больше нуля
    - Если вопрос содержит на сколько увеличилось число просмотров/лайков/комментариев/репортов за определённую дату, то фильтруй video_snapshots по created_at этой таблицы, а НЕ по video_created_at из таблицы videos
    - Верни ТОЛЬКО SQL
    """

    return client, model_name, DB_SCHEMA