import os
import logging
from config.config import Config

logger = logging.getLogger("smart_analyst.services.formatter")

def markdown_to_html(md_content: str, title: str = "Research Report") -> str:
    """
    Converts markdown content into a styled HTML document.
    """
    # Simple markdown parsing (Headers, lists, bold)
    lines = md_content.split("\n")
    html_lines = []
    
    in_list = False
    
    for line in lines:
        stripped = line.strip()
        
        # Close list tag if we are no longer in a list
        if in_list and not stripped.startswith("-") and not stripped.startswith("*"):
            html_lines.append("</ul>")
            in_list = False
            
        if stripped.startswith("# "):
            html_lines.append(f"<h1>{stripped[2:]}</h1>")
        elif stripped.startswith("## "):
            html_lines.append(f"<h2>{stripped[3:]}</h2>")
        elif stripped.startswith("### "):
            html_lines.append(f"<h3>{stripped[4:]}</h3>")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            if not in_list:
                html_lines.append("<ul>")
                in_list = True
            html_lines.append(f"<li>{stripped[2:]}</li>")
        elif not stripped:
            html_lines.append("<br/>")
        else:
            # Inline bold formatting
            formatted_line = stripped
            while "**" in formatted_line:
                formatted_line = formatted_line.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
            html_lines.append(f"<p>{formatted_line}</p>")
            
    if in_list:
        html_lines.append("</ul>")

    html_body = "\n".join(html_lines)
    
    # Styled template
    html_template = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>{title}</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 800px;
            margin: 40px auto;
            padding: 0 20px;
            background-color: #fafafa;
        }}
        h1 {{ color: #0288d1; border-bottom: 2px solid #0288d1; padding-bottom: 10px; }}
        h2 {{ color: #0097a7; margin-top: 30px; }}
        h3 {{ color: #555; }}
        p {{ margin: 10px 0; }}
        ul {{ padding-left: 20px; }}
        li {{ margin-bottom: 5px; }}
        strong {{ color: #111; }}
        br {{ content: ""; display: block; margin: 1em 0; }}
    </style>
</head>
<body>
    {html_body}
</body>
</html>
"""
    return html_template

def export_html_report(filename: str, md_content: str) -> str:
    """
    Exports markdown content into a styled HTML file inside the workspace.
    """
    try:
        title = filename.replace(".md", "").replace(".html", "").replace("_", " ").title()
        html_content = markdown_to_html(md_content, title=title)
        
        base_name = os.path.splitext(os.path.basename(filename))[0] + ".html"
        target_path = os.path.join(os.path.abspath(Config.WORKSPACE_PATH), "reports", base_name)
        
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(html_content)
            
        logger.info(f"HTML report exported successfully to: {target_path}")
        return target_path
    except Exception as e:
        logger.error(f"Failed to export HTML report: {e}")
        raise e
