import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path

class PortfolioVisualizer:
    def __init__(self, price_data: pd.DataFrame, engine, capital, year):
        """
        :param price_data: DataFrame des prix bruts
        :param engine: Instance de PortfolioEngine déjà calculée
        :param capital : Le montant investi
        """
        self.prices = price_data
        self.engine = engine
        self.capital = capital
        self.year = year
        # Appliquer un style esthétique
        plt.style.use('ggplot')

    def plot_performance(self):
        """
        **Génère la courbe de croissance d'un investissement.**

        La fonction `plot_performance()` est l'outil de narration principale du projet. Elle permet de passer de rendements quotidiens abstraits (0.1%, -0.2%) à une représentation concrète : **"Si j'avais investi 1000 €, combien aurais-je aujourd'hui ?"**

        Voici la décomposition de sa logique interne :

        ---
        ### 1. La préparation des données

        ```python
        returns = self.engine.calculate_returns()
        portfolio_log_returns = returns.dot(self.engine.weights)

        ```

        * On récupère d'abord les rendements logarithmiques de chaque actif.
        * On calcule le rendement global du portefeuille chaque jour en multipliant la performance de chaque titre par son poids respectif (via le produit scalaire `.dot`).

        ---
        ### 2. Le passage au rendement cumulé

        ```python
        investment_evolution = 1000 * np.exp(portfolio_log_returns.cumsum())

        ```

        C'est la ligne la plus importante. Elle réalise trois opérations :

        1. **`cumsum()` (Somme cumulée)** : En finance logarithmique, additionner les rendements des jours 1, 2 et 3 donne le rendement total à la fin du jour 3.
        2. **`np.exp(...)`** : Puisque nous avons travaillé en "log", nous utilisons la fonction exponentielle pour revenir aux unités réelles (le multiplicateur de richesse).
        3. **`1000 * ...`** : On multiplie ce multiplicateur par notre capital de départ pour obtenir une valeur en monnaie (euros ou dollars).

        ---
        ### 3. La création du graphique (Matplotlib)

        ```python
        plt.figure(figsize=(12, 6))
        plt.plot(investment_evolution, label="Valeur du Portefeuille", color='blue', lw=2)

        ```

        * **`figsize=(12, 6)`** : On définit une fenêtre large pour bien voir les détails des 10 ans d'historique.
        * **`lw=2` (Line Width)** : On épaissit légèrement la ligne pour une meilleure lisibilité.
        * **`plt.grid(True)`** : L'ajout d'une grille est crucial en finance pour pouvoir lire facilement les valeurs sur l'axe vertical (les prix) par rapport à l'axe horizontal (le temps).

        ---
        ### 4. L'affichage final

        ```python
        plt.show()

        ```

        Cette commande génère la fenêtre interactive. Vous y verrez normalement une courbe qui illustre la puissance des intérêts composés sur une décennie.

        """
        # Calcul du rendement cumulé du portefeuille
        returns = self.engine.calculate_returns()
        portfolio_log_returns = returns.dot(self.engine.weights)
        
        # Transformation en base un capital (Valeur de l'investissement)
        # On utilise cumulative sum sur les logs, puis exponentielle
        investment_evolution = self.capital * np.exp(portfolio_log_returns.cumsum())
        
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(investment_evolution, label="Valeur du Portefeuille", color='#2ecc71', lw=2)
        ax.set_title(f"Évolution d'un investissement de {self.capital} € sur {self.year} ans")
        ax.set_xlabel("Date")
        ax.set_ylabel("Valeur (€)")
        ax.legend()
        ax.grid(True, alpha=0.3)
        #plt.show()
        return fig

    def plot_correlation(self):
        """
        **Génère une Heatmap (carte de chaleur) des corrélations.**

        La fonction `plot_correlation` est l'outil visuel qui permet de vérifier la **santé structurelle** du portefeuille. Son but est d'afficher la matrice de corrélation (que nous avons calculée dans le moteur) sous une forme colorée et intuitive.

        Voici l'explication technique du code :

        ---
        ### 1. Récupération de la matrice

        ```python
        corr_matrix = self.engine.get_correlation_matrix()

        ```

        On appelle d'abord le moteur (`engine`) pour obtenir le tableau numérique des corrélations. Ce tableau contient des chiffres entre -1 et 1 pour chaque paire d'actifs.

        ---
        ### 2. Création de la "Heatmap" (Carte de chaleur)

        C'est ici qu'on utilise la bibliothèque **Seaborn**, qui est spécialisée dans la visualisation statistique élégante :

        ```python
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=0.5)

        ```

        * **`annot=True`** : C'est ce qui écrit les chiffres (ex: 0.85) directement dans les cases. Sans cela, vous n'auriez que des couleurs.
        * **`cmap='coolwarm'`** : C'est le choix de la palette de couleurs.
        * Le **rouge** (warm) indique une forte corrélation positive (les actifs bougent ensemble).
        * Le **bleu** (cool) indique une corrélation faible ou négative (les actifs sont indépendants ou opposés).


        * **`fmt=".2f"`** : On demande à Python d'afficher seulement 2 chiffres après la virgule pour que le graphique reste lisible.
        * **`linewidths=0.5`** : Ajoute une fine ligne blanche entre les cases pour mieux les séparer visuellement.

        ---
        ### 3. Pourquoi ce graphique est-il vital ?

        En un coup d'œil, cette fonction vous dit si vous faites une erreur de débutant :

        * **Si tout est rouge foncé :** Vous n'êtes pas protégé. Si un actif chute, tout chutera. Vous avez simplement "acheté le même risque" plusieurs fois.
        * **Si vous voyez des zones bleues ou pâles :** Félicitations, vous avez une vraie diversification. Cela signifie que vos actifs réagissent différemment aux événements économiques (par exemple, le Bitcoin peut monter quand les actions tech baissent).

        ---
        ### 4. Mise en forme finale

        ```python
        plt.title("Matrice de Corrélation des Actifs")
        plt.show()

        ```

        On ajoute un titre clair et on demande à l'ordinateur d'ouvrir la fenêtre pour afficher le résultat.
        """
        corr_matrix = self.engine.get_correlation_matrix()
        
        # 1. Création explicite de la Figure et de l'Axe
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 2. On passe l'argument 'ax' à seaborn pour qu'il dessine sur notre objet
        sns.heatmap(
            corr_matrix, 
            annot=True, 
            cmap='coolwarm', 
            fmt=".2f", 
            linewidths=0.5,
            ax=ax  # TRÈS IMPORTANT : lie seaborn à notre figure
        )
        
        ax.set_title("Matrice de Corrélation des Actifs")
        #plt.show()
        return fig

    def plot_asset_distribution(self):
        """
        **Génère un graphique en camembert de l'allocation actuelle.**
        
        La fonction `plot_asset_distribution` est la plus simple des trois, mais elle est cruciale pour la validation. Elle crée un **diagramme circulaire (camembert)** qui montre la part de chaque actif dans la valeur totale du portefeuille.

        Voici le détail de son fonctionnement :

        ---
        ### 1. Préparation des données

        ```python
        plt.pie(self.engine.weights, labels=self.engine.tickers, autopct='%1.1f%%', startangle=140)

        ```

        * **`self.engine.weights`** : Ce sont les données numériques (les parts). Si vous avez mis `[0.5, 0.5]`, le cercle sera coupé en deux parts égales.
        * **`labels=self.engine.tickers`** : On utilise les noms des actifs (AAPL, BTC, etc.) pour étiqueter chaque part du gâteau.
        * **`autopct='%1.1f%%'`** : C'est une commande de formatage qui calcule automatiquement le pourcentage de chaque part et l'affiche sur le graphique avec une décimale.
        * **`startangle=140`** : On fait pivoter le graphique de départ pour une meilleure esthétique visuelle (souvent pour éviter que les étiquettes ne se chevauchent).

        ---
        ### 2. Pourquoi est-ce utile ?

        Même si vous avez défini les poids vous-même au départ, cette visualisation permet de :

        1. **Vérifier les erreurs de saisie** : Si vous vouliez 10% de Bitcoin mais que la part semble énorme, vous repérerez tout de suite l'erreur.
        2. **Communication** : Dans un rapport financier, c'est la première image que l'on regarde pour comprendre la "stratégie" (ex: est-ce un portefeuille prudent ou agressif ?).

        ---
        ### 3. Mise en forme

        ```python
        plt.axis('equal') # Assure que le cercle est bien rond
        plt.title("Répartition de l'Allocation du Portefeuille")
        plt.show()

        ```

        L'instruction `axis('equal')` est une astuce technique pour s'assurer que le graphique est un cercle parfait et non une ellipse, ce qui arrive parfois selon la taille de la fenêtre.

        ---
        """
        fig, ax = plt.subplots(figsize=(8, 8))
        ax.pie(
            self.engine.weights, 
            labels=self.engine.tickers, 
            autopct='%1.1f%%', 
            startangle=140,
            colors=plt.cm.Paired(np.linspace(0, 1, len(self.engine.tickers)))
        )
        
        ax.set_title("Répartition de l'Allocation du Portefeuille")
        #plt.show()
        return fig
    

    def save_all_figures(self, output_dir="outputs/figures"):
        path = Path(output_dir)
        path.mkdir(parents=True, exist_ok=True)

        # Dictionnaire corrigé {Nom du fichier : Fonction}
        viz_list = {
            "01_allocation_du_portefeuille.png": self.plot_asset_distribution,
            "02_evolution_d_investissement.png": self.plot_performance, # CORRIGÉ ICI
            "03_matrice_de_correlation.png": self.plot_correlation
        }

        for filename, func in viz_list.items():
            print(f"Génération de {filename}...")
            fig = func() # Appelle la fonction qui retourne maintenant une 'fig'
            
            if fig is not None:
                fig.savefig(path / filename, bbox_inches='tight', dpi=300)
                plt.close(fig) # Libère la mémoire vive

    def plot_comparison(self, engines_list, names_list):
        """
        Affiche plusieurs scénarios de portefeuilles sur le même graphique.
        :param engines_list: Liste d'objets PortfolioEngine
        :param names_list: Liste de chaînes de caractères (ex: ["Prudent", "Agressif"])
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Couleurs pour distinguer les scénarios
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f1c40f']

        for i, engine in enumerate(engines_list):
            # Calcul de l'évolution pour chaque moteur
            returns = engine.calculate_returns()
            portfolio_log_returns = returns.dot(engine.weights)
            investment_evolution = self.capital * np.exp(portfolio_log_returns.cumsum())
            
            # Tracé de la courbe
            ax.plot(investment_evolution, label=names_list[i], color=colors[i % len(colors)], lw=2)

        ax.set_title(f"Comparaison des Scénarios d'Investissement (Base {self.capital} €)")
        ax.set_xlabel("Années")
        ax.set_ylabel("Valeur du Portefeuille (€)")
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        return fig
    
    def plot_efficient_frontier(self, results):
        """Affiche le nuage de points de l'optimisation."""
        fig, ax = plt.subplots(figsize=(10, 7))
        
        # Nuage de points coloré par le Ratio de Sharpe
        scatter = ax.scatter(results[1,:], results[0,:], c=results[2,:], cmap='viridis', marker='o', s=10, alpha=0.3)
        
        # Marquer le meilleur portefeuille
        max_sharpe_idx = np.argmax(results[2])
        ax.scatter(results[1,max_sharpe_idx], results[0,max_sharpe_idx], color='red', marker='*', s=200, label='Sharpe Maximum')
        
        plt.colorbar(scatter, label='Ratio de Sharpe')
        ax.set_title("Simulation de Monte Carlo : Frontière Efficiente")
        ax.set_xlabel("Volatilité Annuelle (Risque)")
        ax.set_ylabel("Rendement Annuel Moyen")
        ax.legend()
        
        return fig
    
    def plot_drawdown(self):
        """Génère un graphique des chutes historiques (Drawdowns)."""
        # On récupère les données calculées par l'engine
        drawdowns = self.engine.calculate_drawdown()
        
        fig, ax = plt.subplots(figsize=(10, 5))
        
        # On remplit la zone sous la courbe pour un effet visuel pro
        ax.fill_between(drawdowns.index, drawdowns, 0, color='red', alpha=0.3)
        ax.plot(drawdowns, color='red', lw=1.5)
        
        ax.set_title("Historique des Pertes (Drawdown)", fontsize=12)
        ax.set_ylabel("Perte relative (%)")
        ax.set_ylim(-1, 0.05) # On limite l'axe Y pour voir les chutes
        ax.grid(True, linestyle='--', alpha=0.6)
        
        return fig