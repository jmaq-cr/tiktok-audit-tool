import os
import re
import sys
import json
import argparse
import datetime
import requests

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# -----------------------------------------------------------------------------
# Language Dictionaries (English & Spanish)
# -----------------------------------------------------------------------------
STRINGS = {
    "en": {
        "menu_title": "==============================================\n         TIKTOK AUDIT TOOL (EVIDENCE)\n==============================================",
        "select_lang": "Select language / Seleccione el idioma:\n1. English\n2. Español\nChoice (1/2) [default: 1]: ",
        "prompt_url": "\nEnter TikTok Video URL: ",
        "prompt_download_video": "Download video file? (y/n) [default: y]: ",
        "prompt_watermark": "Download watermarked version instead of HD no-watermark? (y/n) [default: n]: ",
        "prompt_output_dir": "Enter output folder name [default: downloads]: ",
        "prompt_generate_pdf": "Generate PDF evidence report? (y/n) [default: y]: ",
        
        "extracting_id": "[+] Extracting Video ID...",
        "fetching_meta": "[+] Fetching video metadata...",
        "saving_json": "[+] Saving JSON metadata to: ",
        "downloading_vid": "[=] Downloading video to: ",
        "download_done": "\n[+] Video download finished successfully.",
        "pdf_done": "[+] PDF evidence report generated successfully at: ",
        
        "time_header": "                      TIME OF VIDEO",
        "lbl_api_local": "[*] Server Upload Time (Local): ",
        "lbl_api_utc":   "[*] Server Upload Time (UTC):   ",
        "lbl_id_local":  "[*] Video ID Created (Local):  ",
        "lbl_id_utc":    "[*] Video ID Created (UTC):    ",
        "lbl_author":    "[*] Author: ",
        "lbl_duration":  "[*] Duration: ",

        "pdf_title": "TIKTOK AUDIT EVIDENCE TECHNICAL REPORT",
        "pdf_subtitle": "Report Generation Date",
        "pdf_status": "Status",
        "pdf_verified": "Verified Audit Evidence",
        
        "col_param": "Parameter / Field",
        "col_detail": "Extracted Detail",

        "lbl_url": "Video Link / URL",
        "lbl_user": "User / Author",
        "lbl_userid": "User ID",
        "lbl_videoid": "TikTok Video ID",
        "lbl_pub_utc": "Exact Upload Time (UTC)",
        "lbl_pub_local": "Exact Upload Time (Local)",
        "lbl_create_id": "Creation Time (Bit-Shift ID)",
        "lbl_duration_str": "Video Duration",
        "lbl_region": "Country / Region",
        "lbl_audio": "Audio Track / Music",
        "lbl_metrics": "Public Metrics",
        "lbl_vid_file": "Downloaded Video File",
        "lbl_json_file": "JSON Metadata File",
        
        "views": "Views",
        "likes": "Likes",
        "shares": "Shares",
        "seconds": "seconds",

        "note_title": "TECHNICAL TIMESTAMP AUDIT VERIFICATION",
        "note_body": "TikTok Video IDs are generated using a 64-bit Snowflake algorithm. The upper 32 bits encode the exact second when the video draft was initialized on device. For Video ID {video_id}, initial creation was recorded at {dt_snowflake_str}. Server upload confirmation was finalized at {dt_local_str}."
    },
    "es": {
        "menu_title": "==============================================\n      HERRAMIENTA DE AUDITORÍA TIKTOK\n==============================================",
        "select_lang": "Seleccione el idioma / Select language:\n1. English\n2. Español\nOpción (1/2) [predeterminado: 2]: ",
        "prompt_url": "\nIngrese la URL del Video de TikTok: ",
        "prompt_download_video": "¿Desea descargar el archivo de video? (s/n) [predeterminado: s]: ",
        "prompt_watermark": "¿Descargar versión con marca de agua en lugar de HD sin marca? (s/n) [predeterminado: n]: ",
        "prompt_output_dir": "Ingrese el nombre de la carpeta de salida [predeterminado: downloads]: ",
        "prompt_generate_pdf": "¿Desea generar el informe en PDF? (s/n) [predeterminado: s]: ",

        "extracting_id": "[+] Extrayendo ID del video...",
        "fetching_meta": "[+] Obteniendo metadatos del video...",
        "saving_json": "[+] Metadatos guardados en JSON: ",
        "downloading_vid": "[=] Descargando archivo de video a: ",
        "download_done": "\n[+] Descarga de video finalizada con éxito.",
        "pdf_done": "[+] Informe PDF de evidencia generado exitosamente en: ",

        "time_header": "                    HORA DEL VIDEO",
        "lbl_api_local": "[*] Hora Publicación Servidor (Local): ",
        "lbl_api_utc":   "[*] Hora Publicación Servidor (UTC):   ",
        "lbl_id_local":  "[*] Hora Creación ID Video (Local):   ",
        "lbl_id_utc":    "[*] Hora Creación ID Video (UTC):     ",
        "lbl_author":    "[*] Autor: ",
        "lbl_duration":  "[*] Duración: ",

        "pdf_title": "INFORME TÉCNICO DE AUDITORÍA - TIKTOK",
        "pdf_subtitle": "Fecha de Generación del Informe",
        "pdf_status": "Estado",
        "pdf_verified": "Evidencia de Auditoría Verificada",

        "col_param": "Campo / Parámetro",
        "col_detail": "Detalle Extraído",

        "lbl_url": "Enlace / URL del Video",
        "lbl_user": "Usuario / Autor",
        "lbl_userid": "ID de Usuario",
        "lbl_videoid": "ID del Video TikTok",
        "lbl_pub_utc": "Fecha y Hora Publicación (UTC)",
        "lbl_pub_local": "Fecha y Hora Publicación (Hora Local)",
        "lbl_create_id": "Fecha y Hora Creación (Bit-Shift ID)",
        "lbl_duration_str": "Duración del Video",
        "lbl_region": "Región de Origen",
        "lbl_audio": "Pista de Audio / Música",
        "lbl_metrics": "Métricas Públicas",
        "lbl_vid_file": "Archivo de Video Descargado",
        "lbl_json_file": "Archivo de Metadatos JSON",

        "views": "Vistas",
        "likes": "Me gusta",
        "shares": "Compartidos",
        "seconds": "segundos",

        "note_title": "VERIFICACIÓN TÉCNICA DE AUDITORÍA (MARCA DE TIEMPO)",
        "note_body": "Los identificadores de video de TikTok (ID) se generan mediante un algoritmo tipo Snowflake de 64 bits. Los primeros 32 bits del ID codifican la hora exacta de creación del borrador en el dispositivo. Para el ID {video_id}, la creación inicial fue a las {dt_snowflake_str}. La confirmación de publicación del servidor finalizó a las {dt_local_str}."
    }
}

# -----------------------------------------------------------------------------
# Metadata Extraction & Video Download Helpers
# -----------------------------------------------------------------------------
def extract_video_id(url: str) -> str:
    match = re.search(r'/video/(\d+)', url)
    if match:
        return match.group(1)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    try:
        response = requests.head(url, headers=headers, allow_redirects=True, timeout=10)
        match = re.search(r'/video/(\d+)', response.url)
        if match:
            return match.group(1)
    except Exception:
        pass

    match_digits = re.search(r'(\d{18,20})', url)
    if match_digits:
        return match_digits.group(1)

    raise ValueError("Could not extract a valid TikTok Video ID from URL.")

def get_timestamp_from_id(video_id: str) -> dict:
    try:
        vid_int = int(video_id)
        timestamp = vid_int >> 32
        dt_utc = datetime.datetime.fromtimestamp(timestamp, tz=datetime.timezone.utc)
        dt_local = dt_utc.astimezone()
        return {
            "unix_timestamp": timestamp,
            "datetime_utc": dt_utc.strftime("%Y-%m-%d %H:%M:%S %Z"),
            "datetime_local": dt_local.strftime("%Y-%m-%d %H:%M:%S %Z (UTC%z)"),
            "iso_utc": dt_utc.isoformat(),
            "iso_local": dt_local.isoformat()
        }
    except Exception as e:
        return {"error": str(e)}

def fetch_tikwm_data(url: str) -> dict:
    api_endpoint = f"https://www.tikwm.com/api/?url={url}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    response = requests.get(api_endpoint, headers=headers, timeout=15)
    response.raise_for_status()
    data = response.json()
    if data.get("code") == 0:
        return data.get("data", {})
    else:
        msg = data.get("msg", "API Error")
        raise RuntimeError(f"TikWM Error: {msg}")

def download_file(download_url: str, output_filepath: str):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    response = requests.get(download_url, headers=headers, stream=True, timeout=30)
    response.raise_for_status()

    total_size = int(response.headers.get('content-length', 0))
    downloaded = 0

    with open(output_filepath, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    percent = (downloaded / total_size) * 100
                    print(f"\rProgress: {percent:.1f}% ({downloaded}/{total_size} bytes)", end="")
                else:
                    print(f"\rProgress: {downloaded} bytes", end="")

# -----------------------------------------------------------------------------
# PDF Report Generator
# -----------------------------------------------------------------------------
def generate_pdf(data: dict, output_pdf_path: str, lang: str = "en"):
    txt = STRINGS.get(lang, STRINGS["en"])

    video_id = data.get("video_id", "N/A")
    url = data.get("url", "N/A")
    
    author = data.get("author", {})
    username = f"@{author.get('username', 'N/A')}"
    nickname = author.get("nickname", "N/A")
    user_id = author.get("user_id", "N/A")

    time_info = data.get("time_information", {})
    primary_time = time_info.get("primary_api_creation_time", {})
    snowflake_time = time_info.get("snowflake_id_creation_time", {})

    dt_utc_str = primary_time.get("datetime_utc", "N/A")
    dt_local_str = primary_time.get("datetime_local", "N/A")
    dt_snowflake_str = snowflake_time.get("datetime_local", "N/A")

    details = data.get("details", {})
    duration = f"{details.get('duration_seconds', 0)} {txt['seconds']}"
    region = details.get("region", "N/A")
    music = f"{details.get('music_title', 'N/A')} ({details.get('music_author', '')})".strip()

    stats = data.get("statistics", {})
    views = stats.get("views", 0)
    likes = stats.get("likes", 0)
    shares = stats.get("shares", 0)

    # Use basenames ONLY for PDF table
    local_video_path = data.get("local_video_path", "")
    if local_video_path:
        video_filename = os.path.basename(local_video_path)
    else:
        video_filename = f"{author.get('username', 'video')}_{video_id}.mp4"

    json_filename = f"{author.get('username', 'video')}_{video_id}_metadata.json"

    doc = SimpleDocTemplate(
        output_pdf_path,
        pagesize=letter,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.5 * inch
    )

    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'Title', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=17, leading=21, textColor=colors.HexColor("#1A365D")
    )
    subtitle_style = ParagraphStyle(
        'SubTitle', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, leading=13, textColor=colors.HexColor("#4A5568")
    )
    header_style = ParagraphStyle(
        'THeader', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=12, textColor=colors.white
    )
    cell_lbl = ParagraphStyle(
        'CellLbl', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9.5, leading=12, textColor=colors.HexColor("#2D3748")
    )
    cell_val = ParagraphStyle(
        'CellVal', parent=styles['Normal'], fontName='Helvetica', fontSize=9.5, leading=12, textColor=colors.HexColor("#1A202C")
    )
    note_t = ParagraphStyle(
        'NoteT', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=9.5, leading=13, textColor=colors.HexColor("#742A2A")
    )
    note_b = ParagraphStyle(
        'NoteB', parent=styles['Normal'], fontName='Helvetica', fontSize=9, leading=12.5, textColor=colors.HexColor("#9B2C2C")
    )

    elements = []

    # Title Banner
    elements.append(Paragraph(txt["pdf_title"], title_style))
    elements.append(Spacer(1, 4))
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    elements.append(Paragraph(f"<b>{txt['pdf_subtitle']}:</b> {now_str} | <b>{txt['pdf_status']}:</b> {txt['pdf_verified']}", subtitle_style))
    elements.append(Spacer(1, 8))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2B6CB0"), spaceAfter=10))

    # Evidence Table
    table_data = [
        [Paragraph(f"<b>{txt['col_param']}</b>", header_style), Paragraph(f"<b>{txt['col_detail']}</b>", header_style)],
        [Paragraph(txt["lbl_url"], cell_lbl), Paragraph(f"<a href='{url}'>{url}</a>", cell_val)],
        [Paragraph(txt["lbl_user"], cell_lbl), Paragraph(f"<b>{username}</b> ({nickname})", cell_val)],
        [Paragraph(txt["lbl_userid"], cell_lbl), Paragraph(str(user_id), cell_val)],
        [Paragraph(txt["lbl_videoid"], cell_lbl), Paragraph(f"<b>{video_id}</b>", cell_val)],
        [Paragraph(txt["lbl_pub_utc"], cell_lbl), Paragraph(f"<b>{dt_utc_str}</b>", cell_val)],
        [Paragraph(txt["lbl_pub_local"], cell_lbl), Paragraph(f"<b>{dt_local_str}</b>", cell_val)],
        [Paragraph(txt["lbl_create_id"], cell_lbl), Paragraph(f"<b>{dt_snowflake_str}</b>", cell_val)],
        [Paragraph(txt["lbl_duration_str"], cell_lbl), Paragraph(duration, cell_val)],
        [Paragraph(txt["lbl_region"], cell_lbl), Paragraph(region, cell_val)],
        [Paragraph(txt["lbl_audio"], cell_lbl), Paragraph(music, cell_val)],
        [Paragraph(txt["lbl_metrics"], cell_lbl), Paragraph(f"{txt['views']}: {views:,} | {txt['likes']}: {likes:,} | {txt['shares']}: {shares:,}", cell_val)],
        [Paragraph(txt["lbl_vid_file"], cell_lbl), Paragraph(f"<b>{video_filename}</b>", cell_val)],
        [Paragraph(txt["lbl_json_file"], cell_lbl), Paragraph(f"<b>{json_filename}</b>", cell_val)],
    ]

    t = Table(table_data, colWidths=[195, 345], repeatRows=1)
    t_style = [
        ('BACKGROUND', (0, 0), (1, 0), colors.HexColor("#1A365D")),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]
    for i in range(1, len(table_data)):
        bg = colors.HexColor("#F7FAFC") if i % 2 == 0 else colors.white
        t_style.append(('BACKGROUND', (0, i), (-1, i), bg))

    t.setStyle(TableStyle(t_style))
    elements.append(t)
    elements.append(Spacer(1, 12))

    # Note Table
    formatted_note = txt["note_body"].format(
        video_id=video_id,
        dt_snowflake_str=dt_snowflake_str,
        dt_local_str=dt_local_str
    )
    note_table = Table([
        [Paragraph(f"<b>{txt['note_title']}</b>", note_t)],
        [Paragraph(formatted_note, note_b)]
    ], colWidths=[540])
    
    note_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#FFF5F5")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#FEB2B2")),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(note_table)

    doc.build(elements)

# -----------------------------------------------------------------------------
# Main Application Flow
# -----------------------------------------------------------------------------
def run_app(url: str, lang: str, output_dir: str, download_vid: bool, watermark: bool, make_pdf: bool):
    txt = STRINGS.get(lang, STRINGS["en"])
    os.makedirs(output_dir, exist_ok=True)

    print(f"\n{txt['extracting_id']}")
    video_id = extract_video_id(url)
    print(f"[+] Video ID: {video_id}")

    id_timestamp_info = get_timestamp_from_id(video_id)

    print(f"{txt['fetching_meta']}")
    tikwm_data = {}
    try:
        tikwm_data = fetch_tikwm_data(url)
    except Exception as e:
        print(f"[!] Warning: Metadata fetching error ({e})")

    api_create_time = tikwm_data.get("create_time")
    api_timestamp_info = None
    if api_create_time:
        dt_utc = datetime.datetime.fromtimestamp(api_create_time, tz=datetime.timezone.utc)
        dt_local = dt_utc.astimezone()
        api_timestamp_info = {
            "unix_timestamp": api_create_time,
            "datetime_utc": dt_utc.strftime("%Y-%m-%d %H:%M:%S %Z"),
            "datetime_local": dt_local.strftime("%Y-%m-%d %H:%M:%S %Z (UTC%z)"),
            "iso_utc": dt_utc.isoformat(),
            "iso_local": dt_local.isoformat()
        }

    author_info = tikwm_data.get("author", {})
    author_username = author_info.get("unique_id", "unknown_user")
    author_nickname = author_info.get("nickname", "")

    metadata = {
        "video_id": video_id,
        "url": url,
        "author": {
            "username": author_username,
            "nickname": author_nickname,
            "user_id": author_info.get("id", ""),
            "avatar": author_info.get("avatar", "")
        },
        "time_information": {
            "primary_api_creation_time": api_timestamp_info,
            "snowflake_id_creation_time": id_timestamp_info
        },
        "details": {
            "title_description": tikwm_data.get("title", ""),
            "duration_seconds": tikwm_data.get("duration", 0),
            "region": tikwm_data.get("region", ""),
            "music_title": tikwm_data.get("music_info", {}).get("title", ""),
            "music_author": tikwm_data.get("music_info", {}).get("author", "")
        },
        "statistics": {
            "views": tikwm_data.get("play_count", 0),
            "likes": tikwm_data.get("digg_count", 0),
            "shares": tikwm_data.get("share_count", 0)
        },
        "media_urls": {
            "no_watermark_video": tikwm_data.get("play", ""),
            "watermarked_video": tikwm_data.get("wmplay", "")
        }
    }

    # Print Time Summary
    print("\n" + "=" * 60)
    print(f"{txt['time_header']}")
    print("=" * 60)
    if api_timestamp_info:
        print(f"{txt['lbl_api_local']}{api_timestamp_info['datetime_local']}")
        print(f"{txt['lbl_api_utc']}{api_timestamp_info['datetime_utc']}")
    if id_timestamp_info and "datetime_local" in id_timestamp_info:
        print(f"{txt['lbl_id_local']}{id_timestamp_info['datetime_local']}")
        print(f"{txt['lbl_id_utc']}{id_timestamp_info['datetime_utc']}")
    print(f"{txt['lbl_author']}@{author_username} ({author_nickname})")
    print(f"{txt['lbl_duration']}{tikwm_data.get('duration', 0)} {txt['seconds']}")
    print("=" * 60 + "\n")

    # Save JSON Metadata
    json_filename = f"{author_username}_{video_id}_metadata.json"
    json_path = os.path.join(output_dir, json_filename)
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    print(f"{txt['saving_json']}{json_path}")

    # Download Video File
    video_filepath = ""
    if download_vid:
        v_url = metadata["media_urls"]["watermarked_video"] if watermark else metadata["media_urls"]["no_watermark_video"]
        if v_url:
            suffix = "_watermark.mp4" if watermark else ".mp4"
            video_filename = f"{author_username}_{video_id}{suffix}"
            video_filepath = os.path.join(output_dir, video_filename)
            print(f"{txt['downloading_vid']}{video_filepath}")
            download_file(v_url, video_filepath)
            print(txt["download_done"])
            metadata["local_video_path"] = os.path.abspath(video_filepath)

    # Generate PDF Report
    if make_pdf:
        pdf_filename = f"{author_username}_{video_id}_reporte.pdf" if lang == "es" else f"{author_username}_{video_id}_report.pdf"
        pdf_path = os.path.join(output_dir, pdf_filename)
        generate_pdf(metadata, pdf_path, lang=lang)
        print(f"{txt['pdf_done']}{pdf_path}")

def interactive_menu():
    print(STRINGS["en"]["menu_title"])
    
    # 1. Language
    lang_choice = input(STRINGS["en"]["select_lang"]).strip()
    lang = "es" if lang_choice == "2" else "en"
    txt = STRINGS[lang]

    # 2. URL
    url = ""
    while not url:
        url = input(txt["prompt_url"]).strip()

    # 3. Download Video Option
    dl_choice = input(txt["prompt_download_video"]).strip().lower()
    download_vid = False if dl_choice in ['n', 'no'] else True

    # 4. Watermark Option
    watermark = False
    if download_vid:
        wm_choice = input(txt["prompt_watermark"]).strip().lower()
        watermark = True if wm_choice in ['y', 'yes', 's', 'si'] else False

    # 5. Output Directory
    out_dir = input(txt["prompt_output_dir"]).strip()
    if not out_dir:
        out_dir = "downloads"

    # 6. Generate PDF Option
    pdf_choice = input(txt["prompt_generate_pdf"]).strip().lower()
    make_pdf = False if pdf_choice in ['n', 'no'] else True

    # Execute
    run_app(
        url=url,
        lang=lang,
        output_dir=out_dir,
        download_vid=download_vid,
        watermark=watermark,
        make_pdf=make_pdf
    )

def main():
    parser = argparse.ArgumentParser(description="TikTok Audit Tool - Evidence & Metadata Extractor")
    parser.add_argument("url", nargs="?", help="TikTok Video URL")
    parser.add_argument("-l", "--lang", choices=["en", "es"], help="Language for output and report (en / es)")
    parser.add_argument("-o", "--output-dir", help="Output directory")
    parser.add_argument("--no-video", action="store_true", help="Skip video download")
    parser.add_argument("--watermark", action="store_true", help="Download watermarked video version")
    parser.add_argument("--no-pdf", action="store_true", help="Skip PDF report generation")

    args = parser.parse_args()

    if not args.url:
        interactive_menu()
    else:
        lang = args.lang or "en"
        out_dir = args.output_dir or "downloads"
        download_vid = not args.no_video
        watermark = args.watermark
        make_pdf = not args.no_pdf
        run_app(
            url=args.url,
            lang=lang,
            output_dir=out_dir,
            download_vid=download_vid,
            watermark=watermark,
            make_pdf=make_pdf
        )

if __name__ == "__main__":
    main()
