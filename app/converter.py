from docx import Document
import base64
from io import BytesIO


def convert_word_to_html(input_path: str, output_path: str):
    doc = Document(input_path)
    html_body = ""
    list_open = False

    # Görselleri işlemek için
    image_index = 1
    image_map = {}

    # 1. Görselleri oku ve base64'e dönüştür
    for rel in doc.part._rels:
        rel_obj = doc.part._rels[rel]
        if "image" in rel_obj.target_ref:
            image_data = rel_obj.target_part.blob
            image_ext = rel_obj.target_ref.split(".")[-1]
            image_base64 = base64.b64encode(image_data).decode("utf-8")
            image_map[rel] = f"data:image/{image_ext};base64,{image_base64}"

    # 2. Paragrafları işle
    for para in doc.paragraphs:
        text = ""
        is_list = para.style.name.lower().startswith("list")

        if is_list and not list_open:
            html_body += "<ul>\n"
            list_open = True
        elif not is_list and list_open:
            html_body += "</ul>\n"
            list_open = False

        for run in para.runs:
            run_text = run.text
            if run.bold:
                run_text = f"<strong>{run_text}</strong>"
            if run.italic:
                run_text = f"<em>{run_text}</em>"
            text += run_text

        if is_list:
            html_body += f"<li>{text}</li>\n"
        else:
            style = para.style.name.lower()
            if "heading" in style:
                html_body += f"<h2>{text}</h2>\n"
            elif "title" in style:
                html_body += f"<h1>{text}</h1>\n"
            elif "subtitle" in style:
                html_body += f"<h3>{text}</h3>\n"
            else:
                html_body += f"<p>{text}</p>\n"

    if list_open:
        html_body += "</ul>\n"

    # 3. Tabloları işle
    for table in doc.tables:
        html_body += '<table border="1" cellspacing="0" cellpadding="6">\n'
        for row in table.rows:
            html_body += "<tr>"
            for cell in row.cells:
                cell_text = " ".join([p.text for p in cell.paragraphs])
                html_body += f"<td>{cell_text}</td>"
            html_body += "</tr>\n"
        html_body += "</table>\n"

    # 4. Görselleri HTML’ye göm
    for rel_id, base64_img in image_map.items():
        html_body += f'<p><img src="{base64_img}" alt="Image {image_index}" style="max-width:100%; height:auto;"></p>\n'
        image_index += 1

    # 5. Temel stil ve gövde
    full_html = f"""
    <!DOCTYPE html>
    <html lang="tr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dönüştürülmüş Word Belgesi</title>
        <style>
            body {{
                font-family: 'Segoe UI', sans-serif;
                background: #f7f7f7;
                color: #333;
                margin: 0;
                padding: 0;
            }}
            .container {{
                background: #fff;
                padding: 30px 20px;
                max-width: 900px;
                margin: 30px auto;
                border-radius: 10px;
                box-shadow: 0 0 10px rgba(0,0,0,0.1);
            }}
            h1, h2, h3 {{
                color: #7f1f27;
                margin-top: 25px;
            }}
            p, li {{
                font-size: 16px;
                margin-bottom: 10px;
            }}
            ul {{
                padding-left: 20px;
                margin-bottom: 20px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
                margin-bottom: 20px;
            }}
            th, td {{
                border: 1px solid #ccc;
                padding: 10px;
                text-align: left;
            }}
            img {{
                margin-top: 10px;
                margin-bottom: 20px;
                max-width: 100%;
                height: auto;
            }}
            a {{
                color: #7f1f27;
                text-decoration: underline;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            {html_body}
        </div>
    </body>
    </html>
    """

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(full_html)
