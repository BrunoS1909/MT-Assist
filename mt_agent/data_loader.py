from dataclasses import dataclass
from pathlib import Path
import pandas as pd
from docx import Document
from pypdf import PdfReader


@dataclass
class KnowledgeData:
    produtos: pd.DataFrame
    lojas: pd.DataFrame
    representantes: pd.DataFrame
    knowhow_text: str
    faq_text: str


class DataLoader:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)

    def load_produtos(self) -> pd.DataFrame:
        file_path = self.data_dir / "produtos.xlsx"
        df = pd.read_excel(file_path)
        return df

    def load_lojas(self) -> pd.DataFrame:
        file_path = self.data_dir / "lojas.xlsx"
        df = pd.read_excel(file_path)
        return df

    def load_representantes(self) -> pd.DataFrame:
        file_path = self.data_dir / "representantes.xlsx"
        df = pd.read_excel(file_path)
        return df

    def load_knowhow(self) -> str:
        file_path = self.data_dir / "knowhow.docx"
        doc = Document(file_path)
        paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        return "\n".join(paragraphs)

    def load_faq(self) -> str:
        file_path = self.data_dir / "faq.pdf"
        reader = PdfReader(file_path)
        pages_text = []

        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages_text.append(text.strip())

        return "\n".join(pages_text)

    def load_all(self) -> KnowledgeData:
        return KnowledgeData(
            produtos=self.load_produtos(),
            lojas=self.load_lojas(),
            representantes=self.load_representantes(),
            knowhow_text=self.load_knowhow(),
            faq_text=self.load_faq(),
        )