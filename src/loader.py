import yfinance as yf
import pandas as pd
import os, sys
from pathlib import Path
from datetime import datetime, timedelta

class PortfolioLoader:
    PROJECT_ROOT = Path.cwd().parent
    sys.path.append(str(PROJECT_ROOT))

    def __init__(self, tickers, years, cache_dir= Path(__file__).resolve().parent.parent / "data"):
        self.tickers = tickers
        self.years = years
        self.cache_dir = cache_dir
        self.start_date = (datetime.now() - timedelta(days=years*365)).strftime('%Y-%m-%d')
        self.end_date = datetime.now().strftime('%Y-%m-%d')
        
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)

    def download_data(self):
        """Télécharge les données avec filtrage automatique pour les analyses longues (30 ans)."""
        import streamlit as st # Nécessaire pour afficher l'alerte dans l'interface
        
        print(f"Extraction des données pour : {self.tickers}...")
        
        try:
            raw_data = yf.download(
                tickers=self.tickers, 
                start=self.start_date, 
                end=self.end_date,
                group_by='column'
            )
            
            if raw_data.empty:
                st.error("Aucune donnée trouvée pour ces actifs.")
                return None

            # Extraction sécurisée
            data = raw_data['Adj Close'] if 'Adj Close' in raw_data.columns else raw_data['Close']
            
            if isinstance(data, pd.Series):
                data = data.to_frame()

            # On calcule le nombre de jours attendus sur la période
            # Si un actif a plus de 20% de données manquantes (NaN), on le retire
            initial_tickers = set(data.columns)

            #initial_count = len(data.columns)
            data = data.dropna(axis=1, thresh=int(len(data) * 0.8)) 
            #final_count = len(data.columns)
            final_tickers = set(data.columns)
            actifs_retires = initial_tickers - final_tickers

            if actifs_retires:
                # On transforme le set en chaîne de caractères pour l'affichage
                liste_noms = ", ".join(actifs_retires)
                st.warning(f"⚠️ Actif(s) retiré(s) (historique insuffisant sur 30 ans) : **{liste_noms}**")
            
            # Remplissage des trous restants 
            data = data.dropna(how='all').ffill()
            return data
            
        except Exception as e:
            st.error(f"Erreur lors du téléchargement : {str(e)}")
            return None
    
    def save_to_cache(self, df, filename="portfolio_history.csv"):
        """Sauvegarde les données localement pour économiser l'API."""
        path = os.path.join(self.cache_dir, filename)
        df.to_csv(path)
        print(f"Données sauvegardées dans {path}")

    def load_from_cache(self, filename="portfolio_history.csv"):
        """Charge les données depuis le cache local."""
        path = os.path.join(self.cache_dir, filename)
        if os.path.exists(path):
            return pd.read_csv(path, index_col=0, parse_dates=True)
        return None
    