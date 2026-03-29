from mt_agent.data_loader import DataLoader


def main():
    loader = DataLoader()
    loader.export_cleaned_data()
    print("Arquivos CSV limpos gerados com sucesso na pasta data/")


if __name__ == "__main__":
    main()