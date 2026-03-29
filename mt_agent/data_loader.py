from dataclasses import dataclass
from pathlib import Path
import re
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

    def _clean_column_names(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df.columns = [
            str(col).strip().lower().replace(" ", "_").replace("-", "_")
            for col in df.columns
        ]
        return df

    def _clean_text_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        for col in df.columns:
            if df[col].dtype == "object":
                df[col] = df[col].fillna("").astype(str).str.strip()
        return df

    def _extract_model(self, text: str) -> str:
        if not text:
            return ""

        text_upper = text.upper()

        known_models = [
            "STINGER 2",
            "COSMO SV",
            "TARGO S",
            "BRAKER SV",
            "BRAKER",
            "THUNDER 4 SV",
            "THUNDER 4",
            "ATOM 2 SV",
            "ATOM 2",
            "KRE+S",
            "KRE + S",
        ]

        for model in known_models:
            if model in text_upper:
                return model.replace(" + ", "+").strip()

        return text_upper[:40].strip()

    def load_produtos(self) -> pd.DataFrame:
        file_path = self.data_dir / "produtos.xlsx"
        df = pd.read_excel(file_path)

        df = self._clean_column_names(df)
        df = self._clean_text_columns(df)

        # ajuste manual esperado para sua base
        if "descrição" in df.columns:
            df = df.rename(columns={"descrição": "descricao"})
        if "preço" in df.columns:
            df = df.rename(columns={"preço": "preco"})
        if "varejo" in df.columns:
            df["varejo"] = pd.to_numeric(df["varejo"], errors="coerce")
        if "preco" in df.columns:
            df["preco"] = (
                df["preco"]
                .astype(str)
                .str.replace("R\\$", "", regex=True)
                .str.replace(".", "", regex=False)
                .str.replace(",", ".", regex=False)
            )
            df["preco"] = pd.to_numeric(df["preco"], errors="coerce")

        # criar coluna padronizada de preço
        if "varejo" in df.columns:
            df["preco_final"] = df["varejo"]
        elif "preco" in df.columns:
            df["preco_final"] = df["preco"]
        else:
            df["preco_final"] = None

        # descobrir coluna de descrição
        possible_desc_cols = ["descricao", "descrição", "produto", "modelo", "descricao_completa"]
        desc_col = None
        for col in possible_desc_cols:
            if col in df.columns:
                desc_col = col
                break

        if desc_col:
            df["descricao_padrao"] = df[desc_col]
            df["modelo_base"] = df["descricao_padrao"].apply(self._extract_model)
        else:
            df["descricao_padrao"] = ""
            df["modelo_base"] = ""

        return df

    def load_lojas(self) -> pd.DataFrame:
        file_path = self.data_dir / "lojas.xlsx"
        df = pd.read_excel(file_path)

        df = self._clean_column_names(df)
        df = self._clean_text_columns(df)

        return df

    def load_representantes(self) -> pd.DataFrame:
        file_path = self.data_dir / "representantes.xlsx"
        df = pd.read_excel(file_path)

        df = self._clean_column_names(df)
        df = self._clean_text_columns(df)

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
    
    def export_cleaned_data(self):
        produtos = self.load_produtos()
        lojas = self.load_lojas()
        representantes = self.load_representantes()

        produtos.to_csv(self.data_dir / "produtos.csv", index=False, encoding="utf-8-sig")
        lojas.to_csv(self.data_dir / "lojas.csv", index=False, encoding="utf-8-sig")
        representantes.to_csv(self.data_dir / "representantes.csv", index=False, encoding="utf-8-sig")

    def load_all(self) -> KnowledgeData:
        return KnowledgeData(
            produtos=self.load_produtos(),
            lojas=self.load_lojas(),
            representantes=self.load_representantes(),
            knowhow_text=self.load_knowhow(),
            faq_text=self.load_faq(),
        )
    