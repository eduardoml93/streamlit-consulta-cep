import streamlit as st
import requests
import folium
from streamlit_folium import folium_static
import base64

# Função para carregar a imagem e converter para base64
def get_base64_of_image(file):
    with open(file, "rb") as f:
        return base64.b64encode(f.read()).decode()

# Definir o background com imagem convertida
def set_background(image_file):
    base64_str = get_base64_of_image(image_file)
    css = f"""
    <style>
    .stApp {{
        background-image:
            linear-gradient(rgba(0, 0, 0, 0.5), rgba(0, 0, 0, 0.5)),
            url("data:image/jpg;base64,{base64_str}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    .title-box {{
        background: rgba(0, 0, 0, 0.6);
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        color: white;
        font-size: 28px;
        font-weight: bold;
        width: 60%;
        margin: auto;
    }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

# Aplicar background
set_background("bg.jpg")

# Função para consultar o CEP
def consultar_cep(cep):
    url = f"https://cep.awesomeapi.com.br/json/{cep}"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Erro na consulta. Status: {response.status_code}")
            return None
    except requests.RequestException as e:
        st.error(f"Erro na requisição: {e}")
        return None

# App principal
def main():
    st.markdown('<div class="title-box">Consulta CEP com Mapa</div>', unsafe_allow_html=True)

    cep_input = st.text_input("Digite o CEP (somente números, 8 dígitos):")

    if st.button("Consultar"):
        if len(cep_input) != 8 or not cep_input.isdigit():
            st.warning("Digite um CEP válido com 8 números.")
        else:
            dados = consultar_cep(cep_input)
            if dados and "cep" in dados:
                st.success("✅ CEP encontrado!")

                # Exibe informações do endereço
                st.write(f"**CEP:** {dados.get('cep', '')}")
                st.write(f"**Logradouro:** {dados.get('address_name', '')}")
                st.write(f"**Complemento:** {dados.get('address_extra', '')}")
                st.write(f"**Bairro:** {dados.get('district', '')}")
                st.write(f"**Cidade:** {dados.get('city', '')}")
                st.write(f"**Estado:** {dados.get('state', '')}")

                # Exibe mapa
                lat, lng = float(dados['lat']), float(dados['lng'])
                m = folium.Map(location=[lat, lng], zoom_start=15)
                folium.Marker(
                    location=[lat, lng],
                    popup=f"{dados.get('address_name', '')}, {dados.get('city', '')} - {dados.get('state', '')}",
                    icon=folium.Icon(color='blue')
                ).add_to(m)
                folium_static(m)
            else:
                st.error("CEP não encontrado.")

if __name__ == "__main__":
    main()
