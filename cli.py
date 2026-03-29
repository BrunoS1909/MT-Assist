from mt_agent.data_loader import DataLoader


def main():
    loader = DataLoader()
    data = loader.load_all()

    print("Produtos carregados:", data.produtos.shape)
    print("Lojas carregadas:", data.lojas.shape)
    print("Representantes carregados:", data.representantes.shape)
    print("\nTrecho knowhow:")
    print(data.knowhow_text[:500])
    print("\nTrecho FAQ:")
    print(data.faq_text[:500])


if __name__ == "__main__":
    main()