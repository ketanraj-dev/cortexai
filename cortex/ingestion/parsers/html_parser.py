# cortex/ingestion/parsers/html_parser.py

from pathlib import Path
from typing import List
from cortex.interfaces.parsing import FileParser, ParsedDocument

class HtmlParser(FileParser):
    @property
    def supported_extensions(self) -> List[str]:
        return ['.html', '.htm']

    def parse(self, file_path: Path) -> ParsedDocument:
        from bs4 import BeautifulSoup
        html = file_path.read_text(encoding='utf-8')
        soup = BeautifulSoup(html, 'html.parser')
        for tag in soup(['script', 'style', 'nav', 'footer', 'header']):
            tag.decompose()
        content = soup.get_text(separator='\n', strip=True)
        title = soup.title.string if soup.title else file_path.stem
        return ParsedDocument(
            content=content,
            title=title,
            source_path=str(file_path),
            file_type="html",
            sections=[]
        )