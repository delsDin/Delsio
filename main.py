from tools.integrity import verify_signature
from tools.license_check import verify_license
from src.loader import PortfolioLoader
from src.engine import PortfolioEngine
from src.visualizer import PortfolioVisualizer
from matplotlib import pyplot as plt
import sys

if __name__ == "__main__":
    if not verify_signature():
        print("\n🚫 Programme modifié ou non authentique !\n")
        sys.exit()

    verify_license()
    try :
        # 1. Chargement
        capital = 10000
        years = 2
        loader = PortfolioLoader(tickers=["AAPL", "MSFT", "BTC-USD", "GC=F"], years = 2)
        df = loader.load_from_cache()

        # 2. Calculs
        engine = PortfolioEngine(df, weights=[0.3, 0.3, 0.2, 0.2])

        # 3. Génération des figures (sans plt.show() immédiat)
        viz = PortfolioVisualizer(df, engine, capital, years)
        
        # 1. Lancer l'optimisation
        best_weights, sim_results = engine.optimize_sharpe_ratio()

        # 2. Créer un nouveau moteur avec les "poids parfaits"
        engine_opti = PortfolioEngine(df, weights=best_weights)
        print(f"Poids optimaux trouvés : {dict(zip(loader.tickers, best_weights.round(2)))}")

        # 3. Visualiser la frontière et comparer
        viz = PortfolioVisualizer(df, engine_opti, capital, years)
        viz.plot_efficient_frontier(sim_results)
        plt.show()

        # Comparer l'ancien vs le nouveau
        fig_final = viz.plot_comparison([engine, engine_opti], ["Mon Choix", "Optimisé (Sharpe)"])
        plt.show()

        viz.save_all_figures()
    except KeyboardInterrupt :
       print("\n\nInterruption du prgramme détectée... !")
    except Exception as e :
       print(f"\n\nArrêt du programme. Erreur : {e}")