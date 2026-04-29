import streamlit as st
import pandas as pd
import io

# --- BASE DE DONNÉES DES PRODUITS ---
CATEGORIES = {
    "HUILES": [
        "DINOR JC 20L", "DINOR JC 25L", "DORA JC 20L", "DORA JC 25L", 
        "PALME D'OR JC 20L", "PALME D'OR JC 25L", "DINOR B 12 X 0,25L PET PACK",
        "DINOR B 12 X 1,5L PET CARTON", "DINOR B 15 X 0,9L PET CARTON",
        "DINOR B 20 X 0,5L PET CARTON", "DINOR B 24 X 0,25L PET CARTON",
        "DINOR B 4 X 5L PET CARTON", "DINOR B 6 X 0,9L PET PACK",
        "DINOR B 6 X 1,5L PET PACK", "DINOR B 6 X 3L CARTON",
        "DINOR B 9 X 0,5L PET PACK", "PALME D'OR B 12 X 0,8L PET CARTON",
        "PALME D'OR B 4 X 4L CARTON", "PALME D'OR B 6 X 2L CARTON",
        "EXCELLA 1L (Carton)", "EXCELLA 1L (Pack)", "EXCELLA 2L (Carton)"
    ],
    "RIZ DINOR": [
        "Dinor Riz Thaïlandais 5kX5kg", "Dinor Riz Thaïlandais 900g",
        "Dinor Riz Viet Parf. Prem 5X5kg", "Dinor Riz Viet Parf. Prem 900g",
        "Dinor Riz Viet. Jasmine 5X5kg", "Dinor Riz Viet Jasmine 900g"
    ],
    "RIZ DELICIA": [
        "DELICIA Thaïlandais 5X4,5kg", "DELICIA Sup 5X4,5kg", "DELICIA Sup 900g",
        "DELICIA Viet. Jasmine 5X4,5kg", "DELICIA Viet Jasmine 900g",
        "RICE 50 KG Thaï 100% BROKEN A1 Super",
        "DELICIA RICE - JASMINE FRAG 5% BR 22,5 KG VRAC",
        "DELICIA RICE - 100 % BROKEN 22,5 KG VRAC"
    ],
    "MARGARINE": [
        "SUPREME 20KG", "DELICIA MARGARINE 12 X 900G", "DELICIA MARGARINE 24 X 250G",
        "DELICIA MARGARINE 24 X 450G", "DELICIA MARGARINE SACHET 150 X 25G",
        "DELICIA MARGARINE SACHET 250 X 15G", "SAINT AVE MARGARINE 20 X 500G",
        "SAINT AVE MARGARINE 40 X 200G"
    ],
    "MAYONNAISE": [
        "Delicia Mayonnaise 750g (2X6X750g)", "DINOR MAYONNAISE 12X430G",
        "DINOR MAYONNAISE 6X770G"
    ],
    "SAVON": [
        "MIFA SAVON 24x370G", "MIFA SAVON 40x270G", "MIFA SAVON 60x170G"
    ],
    "DETERGENT": [
        "EAZZY DETERGENT 75GX100", "EAZZY DETERGENT 820GX100",
        "Mifa detergent powder 30G X 120", "Mifa detergent powder 3KG X 1 bucket",
        "Mifa detergent powder 500G X 12", "Mifa detergent powder 75G X 80",
        "Mifa detergent powder 900G X 10"
    ]
}

st.set_page_config(page_title="Inventaire SANIA", layout="wide")
st.title("📦 Gestion de Stock SANIA - Sélection Rapide")

# Initialisation de l'inventaire dans la session
if 'inventaire_final' not in st.session_state:
    st.session_state.inventaire_final = []

# --- ÉTAPE 1 : SÉLECTION ---
st.header("1. Choix des produits")
cat_choisie = st.selectbox("Choisir une catégorie :", list(CATEGORIES.keys()))

# Case à cocher pour TOUT sélectionner
tout_selectionner = st.checkbox(f"Sélectionner TOUS les produits de la catégorie {cat_choisie}")

if tout_selectionner:
    selection_par_defaut = CATEGORIES[cat_choisie]
else:
    selection_par_defaut = []

produits_selectionnes = st.multiselect(
    "Produits à inventorier :", 
    options=CATEGORIES[cat_choisie], 
    default=selection_par_defaut
)

# --- ÉTAPE 2 : REMPLISSAGE ---
if produits_selectionnes:
    st.header("2. Saisie des quantités")
    with st.form("form_saisie"):
        # On affiche par blocs de 3 produits pour que ce soit lisible
        cols = st.columns(3)
        dict_saisie = {}
        
        for i, prod in enumerate(produits_selectionnes):
            with cols[i % 3]:
                dict_saisie[prod] = st.number_input(f"{prod}", min_value=0, step=1, key=f"stock_{prod}")
        
        if st.form_submit_button("✅ Enregistrer dans le rapport"):
            for prod, qte in dict_saisie.items():
                # Calcul automatique du statut
                statut = "EN RUPTURE" if qte == 0 else ("STOCK FAIBLE" if qte < 400 else "STOCK SUFFISANT")
                
                st.session_state.inventaire_final.append({
                    "CATÉGORIE": cat_choisie,
                    "DÉSIGNATION": prod,
                    "STOCK": qte,
                    "STATUT": statut
                })
            st.success("Données ajoutées au récapitulatif !")
            st.rerun()

# --- ÉTAPE 3 : RÉCAPITULATIF ET MODIFICATIONS ---
if st.session_state.inventaire_final:
    st.header("3. Rapport d'Inventaire")
    df = pd.DataFrame(st.session_state.inventaire_final)

    # Style des couleurs
    def colorier_statut(val):
        if val == "EN RUPTURE": return 'background-color: #FF0000; color: white'
        if val == "STOCK FAIBLE": return 'background-color: #FFFF00; color: black'
        if val == "STOCK SUFFISANT": return 'background-color: #008000; color: white'
        return ''

    st.dataframe(df.style.map(colorier_statut, subset=['STATUT']), use_container_width=True)

    # --- OPTIONS DE GESTION ---
    col_del, col_exp = st.columns(2)
    
    with col_del:
        st.subheader("🗑️ Supprimer une erreur")
        ligne_index = st.number_input("Numéro de la ligne à retirer :", min_value=0, max_value=len(df)-1, step=1)
        if st.button("Supprimer cette ligne"):
            st.session_state.inventaire_final.pop(ligne_index)
            st.rerun()

    with col_exp:
        st.subheader("📥 Exporter")
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            df.to_excel(writer, index=False)
        
        st.download_button(
            label="Télécharger le fichier EXCEL",
            data=buffer.getvalue(),
            file_name="stock inventaire_de distributeur.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    if st.button("Effacer tout l'inventaire"):
        st.session_state.inventaire_final = []
        st.rerun()