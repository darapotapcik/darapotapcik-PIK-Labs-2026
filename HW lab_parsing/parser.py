import argparse
import os
import re
import time
from datetime import datetime
import pandas as pd
import requests
from bs4 import BeautifulSoup
def check_robots(base_url, headers):
    try:
        resp = requests.get(f"{base_url}/robots.txt", headers=headers, timeout=5)
        print("Статус robots.txt:", resp.status_code)
    except requests.RequestException as e:
        print("Не удалось проверить robots.txt:", e)
def fetch_html_with_retries(url, headers, retries=3, delay=1.0):
    for attempt in range(1, retries + 1):
        try:
            print(f"Попытка загрузки {attempt} из {retries}...")
            resp = requests.get(url, headers=headers, timeout=10)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            if "Burj Khalifa" in resp.text:
                return resp.text
        except requests.RequestException as e:
            print(f"Ошибка сети на попытке {attempt}: {e}")
        time.sleep(delay)
    if os.path.exists("wiki.html"):
        print("Читаем локальный файл wiki.html...")
        with open("wiki.html", "r", encoding="utf-8") as f:
            return f.read()
    return ""
def parse_tables(html_content, source_url):
    soup = BeautifulSoup(html_content, "lxml")
    tables = soup.find_all("table")
    collection_date = datetime.now().strftime("%Y-%m-%d")
    parsed_data = []
    seen_names = set()
    for tbl in tables:
        text_tbl = tbl.get_text()
        if "Floors" not in text_tbl:
            continue
        rows = tbl.find_all("tr")
        if len(rows) < 20:
            continue
        is_under_construction = "Planned" in text_tbl
        status_label = "Строящиеся" if is_under_construction else "Построенные"
        header_cells = rows[0].find_all(["th", "td"])
        col_map = {}
        col_idx = 0
        for cell in header_cells:
            txt = cell.get_text(" ", strip=True).lower()
            colspan = int(cell.get("colspan", 1))
            if "name" in txt or "building" in txt:
                col_map["name"] = col_idx
            elif "height" in txt:
                col_map["height_m"] = col_idx
            elif "floor" in txt:
                col_map["floors"] = col_idx
            elif "city" in txt:
                col_map["city"] = col_idx
            elif "country" in txt:
                col_map["country"] = col_idx
            elif "year" in txt or "built" in txt or "completion" in txt:
                col_map["year"] = col_idx
            col_idx += colspan
        if all(k in col_map for k in ["name", "height_m", "floors", "city", "country", "year"]):
            total_cols = col_idx
            rowspan_memory = {}
            for tr in rows[1:]:
                cells = tr.find_all(["td", "th"])
                if not cells:
                    continue
                row_values = []
                c_idx = 0
                for idx in range(total_cols):
                    if idx in rowspan_memory:
                        val, count = rowspan_memory[idx]
                        row_values.append(val)
                        if count > 1:
                            rowspan_memory[idx] = (val, count - 1)
                        else:
                            del rowspan_memory[idx]
                    else:
                        if c_idx < len(cells):
                            cell = cells[c_idx]
                            text = cell.get_text(" ", strip=True)
                            text = re.sub(r"\[.*?\]", "", text)
                            text = text.replace("\xa0", " ").strip()
                            row_values.append(text)
                            if cell.has_attr("rowspan"):
                                try:
                                    r_span = int(cell["rowspan"])
                                    if r_span > 1:
                                        rowspan_memory[idx] = (text, r_span - 1)
                                except ValueError:
                                    pass
                            c_idx += 1
                        else:
                            row_values.append("")

                try:
                    name = row_values[col_map["name"]].replace("†", "").strip()
                    if not name or name.lower() in ["name", "building", "m", "ft"]:
                        continue
                    raw_h = row_values[col_map["height_m"]]
                    if "ft" in raw_h and "m" not in raw_h:
                        continue
                    height_part = re.split(r"m|\(", raw_h)[0]
                    height_m_clean = re.sub(r"[^\d.]", "", height_part)
                    floors_match = re.search(r"\d+", row_values[col_map["floors"]])
                    floors_clean = floors_match.group(0) if floors_match else None
                    year_match = re.search(r"\d{4}", row_values[col_map["year"]])
                    year_clean = year_match.group(0) if year_match else None
                    city = row_values[col_map["city"]]
                    country = row_values[col_map["country"]]
                    if country == "UAE":
                        country = "United Arab Emirates"
                    if name not in seen_names and height_m_clean and floors_clean and year_clean:
                        h_val = float(height_m_clean)
                        if 250 <= h_val <= 1010:
                            seen_names.add(name)
                            parsed_data.append({
                                "name": name,
                                "status": status_label,
                                "city": city,
                                "country": country,
                                "height_m": h_val,
                                "floors": int(floors_clean),
                                "year": int(year_clean),
                                "source_url": source_url,
                                "collection_date": collection_date,
                            })
                except (IndexError, KeyError, ValueError):
                    continue
    df = pd.DataFrame(parsed_data)
    df["decade"] = (df["year"] // 10) * 10
    df["avg_floor_height"] = round(df["height_m"] / df["floors"], 2)
    return df
def main():
    parser = argparse.ArgumentParser(description="Парсер высочайших зданий мира")
    parser.add_argument("--url", default="https://wikipedia.org")
    parser.add_argument("--output", default="buildings.csv")
    parser.add_argument("--delay", type=float, default=1.0)
    parser.add_argument("--retries", type=int, default=3)
    args = parser.parse_args()
    headers = {"User-Agent": "StudentLabBot/1.0 (Educational project)"}
    check_robots("https://wikipedia.org", headers)
    time.sleep(args.delay)
    html = fetch_html_with_retries(args.url, headers, retries=args.retries, delay=args.delay)
    if not html:
        print("Не удалось получить HTML.")
        return
    df = parse_tables(html, args.url)
    df.to_csv(args.output, index=False, encoding="utf-8")
    print(f"\nГотово! Сохранено записей: {len(df)} в файл {args.output}")
    print(df["status"].value_counts())
if __name__ == "__main__":
    main()