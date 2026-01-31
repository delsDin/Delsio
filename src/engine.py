import numpy as np
import pandas as pd

class PortfolioEngine:
    def __init__(self, price_data: pd.DataFrame, weights: list = None):
        """
        :param price_data: DataFrame des prix (issu du Loader)
        :param weights: Liste des poids des actifs (ex: [0.4, 0.4, 0.2])
        """
        self.prices = price_data
        self.tickers = price_data.columns
        self.weights = weights
        
        # Si aucun poids n'est défini, on répartit équitablement (Equal Weight)
        if weights is None:
            self.weights = np.array([1.0 / len(self.tickers)] * len(self.tickers))
        elif len(self.tickers) != len(self.weights):
            raise ValueError(f"Incohérence : {len(self.tickers)} actifs vs {len(self.weights)} poids.")
        else :
            self.weights = np.array(weights)

    def calculate_returns(self):
        """
        Calcule les rendements logarithmiques quotidiens.
        Cette fonction est le cœur financier de votre moteur de calcul. Elle transforme une liste de prix bruts (ex: 150€, 155€...) en une liste de **variations massées**, ce qui permet de mesurer la vitesse à laquelle votre argent travaille.

        Voici l'explication ligne par ligne de la mécanique interne :

        ### 1. `self.prices.shift(1)` : Le décalage temporel

        Pour calculer une variation, il faut comparer le prix d'aujourd'hui () avec celui d'hier ().

        * **`shift(1)`** : Cette méthode de Pandas "pousse" toutes les données d'une ligne vers le bas.
        * **Résultat** : Sur la ligne du 2 janvier, vous vous retrouvez avec le prix du 2 janvier et, juste à côté, le prix du 1er janvier.

        ### 2. `self.prices / self.prices.shift(1)` : Le ratio de croissance

        Ici, on divise le prix actuel par le prix précédent.

        * Si le résultat est **1.05**, l'actif a pris 5%.
        * Si c'est **0.95**, il a perdu 5%.

        ### 3. `np.log(...)` : Pourquoi le Logarithme ?

        C'est là que réside la sophistication financière. Au lieu d'utiliser un rendement simple , on utilise le logarithme népérien.

        **Les 3 avantages majeurs :**

        * **Additivité temporelle** : La somme des rendements log de chaque jour sur un an est égale au rendement log total de l'année. Ce n'est pas vrai avec les pourcentages classiques (perdre 10% puis gagner 10% ne revient pas à 0%).
        * **Normalité** : Les rendements log tendent à suivre une distribution "normale" (courbe en cloche), ce qui rend les calculs de risques et de probabilités beaucoup plus fiables.
        * **Symétrie** : Une hausse de 10% suivie d'une baisse de 10% en log donne exactement 0.

        ### 4. `.dropna()` : Le nettoyage final

        Lorsqu'on fait un `shift(1)`, la toute première ligne du tableau n'a pas de "jour précédent". Elle devient donc une valeur nulle (`NaN`).

        * **`.dropna()`** supprime cette première ligne vide pour éviter que les fonctions mathématiques suivantes (comme la moyenne ou l'écart-type) ne renvoient une erreur ou un résultat incohérent.

        ---

        ### Résumé visuel

        Si vos prix sont : `[100, 110, 105]`

        1. `shift(1)` donne : `[NaN, 100, 110]`
        2. Division donne : `[NaN, 1.1, 0.954]`
        3. `np.log` donne : `[NaN, 0.095, -0.046]`
        4. `dropna` donne : `[0.095, -0.046]` (Vos rendements exploitables).

        Index (Date),   Prix Original,  shift(1) (Prix d'hier)
        Jour 1,         100,            NaN (Rien avant)
        Jour 2,         110,            100
        Jour 3,         105,            110
        """
        # log(P_t / P_t-1)
        return np.log(self.prices / self.prices.shift(1)).dropna()

    def portfolio_performance(self):
        """
        **Calcule les métriques clés du portefeuille global.**

        La fonction `portfolio_performance()` est le moteur de synthèse du simulateur. Son rôle est de transformer des milliers de lignes de rendements quotidiens en trois chiffres clés que tout investisseur surveille.

        Voici le détail de sa mécanique interne :
         ---
        ### 1. Le calcul du rendement du portefeuille

        ```python
        portfolio_return = returns.dot(self.weights)

        ```

        C'est ici que les choix d'allocation interviennent.

        * **`returns`** : Est une matrice (un tableau) contenant les rendements de chaque actif (AAPL, BTC, etc.).
        * **`dot(self.weights)`** : C'est un **produit scalaire**. Pour chaque jour, Python multiplie le rendement de l'actif par son poids (ex: 30%) et additionne le tout.
        * **Résultat** : Vous obtenez une seule colonne qui représente la performance quotidienne de l'ensemble de votre "panier" d'actions.

        ---
        ### 2. Le Rendement Cumulé (Le profit total)

        ```python
        cumulative_return = np.exp(portfolio_return.sum()) - 1

        ```

        * **`sum()`** : Comme nous utilisons des rendements logarithmiques, la somme de tous les rendements quotidiens donne le rendement total sur 10 ans.
        * **`np.exp(...) - 1`** : Cette étape est mathématiquement nécessaire pour "sortir" du monde logarithmique et revenir à un pourcentage classique que nous comprenons tous (ex: +150%).

        ---
        ### 3. La Volatilité Annualisée (Le risque)

        ```python
        annual_volatility = portfolio_return.std() * np.sqrt(252)

        ```

        * **`std()`** (Écart-type) : Elle mesure à quel point les rendements quotidiens s'écartent de la moyenne. Plus ce chiffre est élevé, plus l'investissement est "nerveux" ou risqué.
        * **`np.sqrt(252)`** : On multiplie par la racine carrée de 252 (jours de bourse dans une année) pour transformer une volatilité quotidienne en une statistique annuelle comparable.

        ---
        ### 4. Le Ratio de Sharpe (L'efficacité)

        ```python
        sharpe_ratio = (portfolio_return.mean() * 252) / annual_volatility

        ```

        C'est l'indicateur ultime pour comparer deux portefeuilles. Il répond à la question : *"Est-ce que mon rendement vaut le stress (la volatilité) subi ?"*

        * **Calcul** : On divise le rendement annuel moyen par la volatilité.
        * **Lecture** :
        * `< 1` : Médiocre.
        * `1 à 2` : Très bon.
        * `> 3` : Exceptionnel (souvent irréaliste sur le long terme).

        ---
        ### 5. Le Dictionnaire de sortie

        La fonction retourne un **dictionnaire** (`{}`). Très pratique pour récupérer facilement ces valeurs pour les afficher dans une interface ou un rapport visuel.
        """
        returns = self.calculate_returns()
        
        # Rendement quotidien moyen du portefeuille (produit scalaire)
        portfolio_return = returns.dot(self.weights)
        
        # 1. Rendement cumulé total
        cumulative_return = np.exp(portfolio_return.sum()) - 1
        
        # 2. Volatilité annualisée
        # On multiplie par racine de 252 (jours de bourse par an)
        annual_volatility = portfolio_return.std() * np.sqrt(252)
        
        # 3. Ratio de Sharpe (en supposant un taux sans risque à 0%)
        sharpe_ratio = (portfolio_return.mean() * 252) / annual_volatility
        
        return {
            "Rendement Cumulé": cumulative_return,
            "Volatilité Annuelle": annual_volatility,
            "Ratio de Sharpe": round(sharpe_ratio, 2)
        }

    def get_correlation_matrix(self):
        """Retourne la matrice de corrélation entre les actifs."""
        return self.calculate_returns().corr()
    
    def optimize_sharpe_ratio(self):
        returns = self.calculate_returns()
        num_assets = len(self.tickers)
        num_portfolios = 5000
        
        # Doit être (3, 5000)
        results = np.zeros((3, num_portfolios))
        weights_record = []

        for i in range(num_portfolios):
            weights = np.random.random(num_assets)
            weights /= np.sum(weights)
            weights_record.append(weights)
            
            # Rendement annuel (252 jours)
            p_ret = np.sum(returns.mean() * weights) * 252
            # Volatilité annuelle
            p_std = np.sqrt(np.dot(weights.T, np.dot(returns.cov() * 252, weights)))
            
            results[0,i] = p_ret
            results[1,i] = p_std
            results[2,i] = p_ret / p_std # Sharpe Ratio

        max_sharpe_idx = np.argmax(results[2])
        return weights_record[max_sharpe_idx], results
    
    # Dans src/engine.py
    def calculate_drawdown(self):
        """Calcule le drawdown historique du portefeuille."""
        returns = self.calculate_returns()
        portfolio_returns = returns.dot(self.weights)
        cumulative_wealth = (1 + portfolio_returns).cumprod()
        
        # Calcul des sommets historiques (Running Max)
        peaks = cumulative_wealth.cummax()
        
        # Drawdown = (Valeur actuelle / Sommet) - 1
        drawdowns = (cumulative_wealth / peaks) - 1
        return drawdowns
    
    # Dans ton engine.py ou directement dans la fonction de calcul
    def calculate_portfolio_value(self, capital_initial):
        returns = self.calculate_returns()
        portfolio_log_returns = returns.dot(self.weights)
        
        # On transforme les rendements log en valeur monétaire réelle
        valeur_temporelle = capital_initial * np.exp(portfolio_log_returns.cumsum())
        return valeur_temporelle