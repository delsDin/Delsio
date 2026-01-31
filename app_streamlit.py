from tools.integrity import verify_signature
from tools.license_check import verify_license
import sys
import streamlit as st
from src.loader import PortfolioLoader
from src.engine import PortfolioEngine
from src.visualizer import PortfolioVisualizer
from matplotlib import pyplot as plt
import pandas as pd

# --- BLOC DE SÉCURITÉ CRITIQUE ---
if not verify_signature():
    st.error("🚫 Programme modifié ou non authentique !")
    st.info("Veuillez contacter le développeur pour obtenir une version valide.")
    st.stop() # Arrête l'exécution de Streamlit pour cette session

if not verify_license():
    st.warning("🔑 Licence invalide.")
    st.info("Veuillez contacter le développeur pour obtenir une version valide.")
    st.stop()

try :
    # --- CONFIGURATION INITIALE ---
    st.set_page_config(page_title="QuantTerminal Pro", layout="wide")
    st.title("🚀 Terminal d'Analyse de Portefeuille")

    if 'results_ready' not in st.session_state:
        st.session_state.results_ready = False
        st.session_state.opti_results = None

    # --- SIDEBAR : ÉTAPES 1 & 2 DU MENU ---
    with st.sidebar:
        st.header("⚙️ Configuration")

        capital_initial = st.sidebar.number_input(
            "Capital Initial (€)", 
            min_value=100, 
            value=10000, 
            step=500,
            help="Définissez le montant total investi au départ."
        )

        # Chargement de la liste du fichier CSV
        df_sp500 = pd.read_csv('data/constituents.csv')
        liste_tickers_sp500 = df_sp500['Symbol'].tolist()

        # Dans la sidebar
        with st.sidebar:
            st.header("⚙️ 1. Configuration")
            tickers = st.multiselect(
                "Sélectionnez vos actifs (502 dispos)", 
                liste_tickers_sp500, 
                default=["AAPL", "MSFT", "GOOGL"]
            )
        years = st.slider("Période d'analyse (Années)", 1, 30, 30)

        st.subheader("⚖️ Pondérations")
        weights = []
        for t in tickers:
            w = st.number_input(f"Poids {t} (%)", 0, 100, 100 // len(tickers))
            weights.append(w / 100)
        
        if st.button("🚀 Lancer l'Analyse Complète"):
            loader = PortfolioLoader(tickers, years)
            df = loader.download_data() # Cette fonction filtre les actifs

            if sum(weights) != 1.0:
                st.error("La somme des poids doit faire 100%.")
            else:
                tickers_valides = df.columns.tolist()
                dict_poids = dict(zip(tickers, weights))
                # On extrait seulement les poids des actifs valides
                poids_valides = [dict_poids[t] for t in tickers_valides]
                # On normalise pour que la somme fasse 100% même après suppression d'actifs
                total_poids = sum(poids_valides)
                poids_finaux = [w / total_poids for w in poids_valides]

                # On effectue les calculs lourds une seule fois ici
                loader = PortfolioLoader(tickers, years)
                df = loader.download_data()
                engine = PortfolioEngine(df, poids_finaux)
                
                # On stocke TOUT dans la session
                st.session_state.engine = engine
                st.session_state.df = df
                st.session_state.results_ready = True
                # On force le calcul de l'optimisation pour l'avoir en mémoire
                st.session_state.opti_results = engine.optimize_sharpe_ratio()
        

    # --- CORPS PRINCIPAL : ÉTAPES 3, 4 & 6 DU MENU ---
    if st.session_state.results_ready:
        
        engine = st.session_state.engine
        df = st.session_state.df
        viz = PortfolioVisualizer(df, engine, capital_initial, years)

        # CRÉATION DES ONGLETS (Le niveau supérieur !)
        tab_perf, tab_risk, tab_opti = st.tabs(["📈 Performance", "🛡️ Stress Test & Risque", "🧬 Optimisation"])

        with tab_perf:
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.subheader("📈 Statistiques Clés")
                stats = engine.portfolio_performance()
                st.metric("Rendement Total", f"{stats['Rendement Cumulé']:.2%}")
                st.metric("Volatilité Annuelle", f"{stats['Volatilité Annuelle']:.2%}")
                st.metric("Ratio de Sharpe", f"{stats['Ratio de Sharpe']:.2f}")
                
                # Camembert
                st.pyplot(viz.plot_asset_distribution())

            with col2:
                st.subheader("🚀 Performance Historique")
                st.pyplot(viz.plot_performance())
                
                st.subheader("🔗 Corrélations")
                st.pyplot(viz.plot_correlation())

        with tab_risk:
            st.subheader("🛡️ Analyse de Résilience")
            
            # 1. Calcul du Max Drawdown (en valeur)
            dd_series = engine.calculate_drawdown()
            max_dd = dd_series.min()
            
            col_a, col_b = st.columns(2)
            col_a.metric("Pire chute historique (Max DD)", f"{max_dd:.2%}", delta_color="inverse")
            
            # 2. Recommandation basée sur le risque
            if max_dd < -0.30:
                col_b.warning("Ce portefeuille est très volatil. Êtes-vous prêt à perdre 30% de votre capital temporairement ?")
            else:
                col_b.success("Le profil de risque semble maîtrisé pour un investisseur modéré.")

            # 3. Affichage du graphique
            st.pyplot(viz.plot_drawdown())
            
        with tab_opti:
            st.subheader("🧬 Paramètres Avancés & Optimisation")
            st.write("Calcul automatique de la Frontière Efficiente")

            # On lance le calcul directement
            with st.spinner("Optimisation des 5000 scénarios en cours..."):
                best_w, sim_res = st.session_state.opti_results
                st.pyplot(viz.plot_efficient_frontier(sim_res))
                st.table(pd.DataFrame({"Actif": engine.tickers, "Poids": best_w}))
    else:
        st.info("Veuillez configurer votre portefeuille et cliquer sur 'Lancer l'Analyse' dans le menu latéral.")


    with st.sidebar:
        st.divider()
        st.header("📂 5. Rapport & Export")
        
        # Bouton pour l'export CSV (Étape 5.2)
        if 'df' in locals():
            st.download_button(
                label="📥 Exporter les données (CSV)",
                data=df.to_csv().encode('utf-8'),
                file_name='donnees_portefeuille.csv',
                mime='text/csv'
            )
        
        # Résumé Exécutif (Étape 5.4)
        if st.button("📝 Générer Résumé Exécutif"):
            st.session_state.show_summary = True

        st.divider()
        st.header("⚙️ 6. Paramètres Avancés")
        
        # Définir le taux sans risque (Étape 6.4)
        risk_free_rate = st.number_input("Taux sans risque (%)", value=2.0) / 100
        
        # Réinitialisation (Étape 6.6)
        if st.button("🔄 Réinitialiser tout"):
            st.cache_data.clear()
            st.rerun()
        try:
            if st.session_state.get('show_summary', False):
                st.info(f"""
                **Résumé Exécutif du Portefeuille**
                - **Actifs :** {', '.join(tickers)}
                - **Capital Initial :** {capital_initial} €
                - **Rendement Total :** {stats.get('Rendement Cumulé', 0):.2%}
                - **Risque (Sharpe) :** {stats.get('Ratio de Sharpe', 0):.2f}
                """)
                if st.button("Fermer le résumé"):
                    st.session_state.show_summary = False
        except Exception as e:
            print(f"Erreur : {e}")
except Exception as e:
    # Point 🔐 : Messages d'erreur explicites
    st.error(f"⚠️ Arrêt du programme. Erreur système : {e}")