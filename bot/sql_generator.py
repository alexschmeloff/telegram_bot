# sql_generator.py

import re


def sql_generator(user_question: str, used_model, client, model_name, DB_SCHEMA) -> tuple[str, dict]:
    response = None
    failures: list[tuple[str, str, str]] = []
    try:
        if used_model == "OPENAI" or used_model == "GROQ":
            response = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": DB_SCHEMA},
                    {"role": "user", "content": user_question}
                ],
                max_tokens=200,
                temperature=0
            )
        else:
            response = client.models.generate_content(
                model=model_name,
                contents=f"{DB_SCHEMA}\n\nВопрос: {user_question}"
            )
        print(f"\nТекущая модель: {model_name}\n")
    except Exception as e:
        etype = type(e).__name__
        msg = str(e)
        failures.append((model_name, etype, msg))
        print("Модель не доступна!")
        return ""

    if response is None:
        lines = ["Нет ответа от модели. Ошибка:"]
        for mod, etype, msg in failures:
            short_msg = (msg[:300] + "...") if len(msg) > 300 else msg
            lines.append(f"- {mod}: {etype}: {short_msg}")
        lines.append("")
        summary = "\n".join(lines)
        raise RuntimeError(summary)

    if used_model == "OPENAI" or used_model == "GROQ": 
        sql = response.choices[0].message.content.strip()
    else:
        sql = response.text.strip()

    sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\s*```$", "", sql, flags=re.IGNORECASE)

    return sql
