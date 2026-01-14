"""
Analyse avancée : Espace 5D, Théorie du Chaos, CUSUM, Règles d'Association
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.spatial.distance import pdist, squareform
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from mlxtend.frequent_patterns import apriori, association_rules
from collections import Counter, defaultdict
import warnings
warnings.filterwarnings('ignore')


class ChaosAnalysis5D:
    """Analyse de l'espace 5D et théorie du chaos"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.results = {}
    
    def prepare_5d_space(self, df_processed):
        """Prépare l'espace 5D à partir des 5 numéros"""
        df_5d = []
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) == 0:
                continue
            
            # Créer les vecteurs 5D pour chaque tirage
            vectors = []
            for idx, row in df_jour.iterrows():
                vector = [
                    row.get('Number 1', 0),
                    row.get('Number 2', 0),
                    row.get('Number 3', 0),
                    row.get('Number 4', 0),
                    row.get('Number 5', 0)
                ]
                if all(v > 0 for v in vector):
                    vectors.append(vector)
            
            if vectors:
                df_5d.append({
                    'jour': jour,
                    'vectors': np.array(vectors),
                    'count': len(vectors)
                })
        
        return df_5d
    
    def calculate_chaos_metrics(self, vectors):
        """Calcule les métriques de chaos dans l'espace 5D"""
        if len(vectors) < 10:
            return None
        
        # Normaliser les vecteurs
        vectors_norm = (vectors - vectors.mean(axis=0)) / (vectors.std(axis=0) + 1e-10)
        
        # 1. Dimension de corrélation (Correlation Dimension)
        # Utiliser la méthode des voisins les plus proches
        distances = pdist(vectors_norm, metric='euclidean')
        distance_matrix = squareform(distances)
        
        # Calculer la dimension de corrélation
        epsilons = np.logspace(-2, 0, 20)
        correlation_sums = []
        
        for eps in epsilons:
            count = np.sum(distance_matrix < eps) - len(vectors)  # Exclure la diagonale
            correlation_sums.append(count / (len(vectors) * (len(vectors) - 1)))
        
        # Dimension de corrélation (pente de la courbe log-log)
        log_eps = np.log(epsilons)
        log_c = np.log(np.array(correlation_sums) + 1e-10)
        valid = np.isfinite(log_eps) & np.isfinite(log_c) & (log_c > -10)
        
        if np.sum(valid) > 5:
            correlation_dim = np.polyfit(log_eps[valid], log_c[valid], 1)[0]
        else:
            correlation_dim = None
        
        # 2. Exposant de Lyapunov (approximation)
        # Calculer la divergence moyenne des trajectoires
        if len(vectors) > 20:
            divergences = []
            for i in range(min(100, len(vectors) - 1)):
                diff = vectors_norm[i+1] - vectors_norm[i]
                divergences.append(np.linalg.norm(diff))
            
            if divergences:
                lyapunov_approx = np.mean(np.log(np.array(divergences) + 1e-10))
            else:
                lyapunov_approx = None
        else:
            lyapunov_approx = None
        
        # 3. Entropie de Kolmogorov-Sinai (approximation via entropie de Shannon)
        # Calculer la distribution des distances
        if len(distances) > 0:
            hist, bins = np.histogram(distances, bins=20)
            probs = hist / (np.sum(hist) + 1e-10)
            probs = probs[probs > 0]
            kolmogorov_entropy = -np.sum(probs * np.log2(probs + 1e-10))
        else:
            kolmogorov_entropy = None
        
        # 4. Dimension fractale (box-counting simplifié)
        # Diviser l'espace en boîtes et compter
        n_boxes = 10
        box_size = 1.0 / n_boxes
        boxes_occupied = set()
        
        for vec in vectors_norm:
            box_coords = tuple((vec // box_size).astype(int))
            boxes_occupied.add(box_coords)
        
        if len(boxes_occupied) > 0:
            fractal_dim = -np.log(len(boxes_occupied)) / np.log(box_size)
        else:
            fractal_dim = None
        
        # 5. Attracteur étrange (variance dans chaque dimension)
        variances = np.var(vectors_norm, axis=0)
        attractor_strength = np.mean(variances)
        
        return {
            'correlation_dimension': correlation_dim,
            'lyapunov_exponent': lyapunov_approx,
            'kolmogorov_entropy': kolmogorov_entropy,
            'fractal_dimension': fractal_dim,
            'attractor_strength': attractor_strength,
            'n_vectors': len(vectors)
        }
    
    def analyze_5d_chaos(self, df_processed):
        """Analyse complète de l'espace 5D et du chaos"""
        print("\n🌌 ANALYSE DE L'ESPACE 5D - THÉORIE DU CHAOS")
        print("="*70)
        
        df_5d = self.prepare_5d_space(df_processed)
        chaos_results = {}
        
        for data in df_5d:
            jour = data['jour']
            vectors = data['vectors']
            
            print(f"\n📊 {jour.upper()} - {data['count']} vecteurs 5D")
            
            # Métriques de chaos
            chaos_metrics = self.calculate_chaos_metrics(vectors)
            
            if chaos_metrics:
                print(f"  Dimension de corrélation : {chaos_metrics['correlation_dimension']:.3f}" if chaos_metrics['correlation_dimension'] else "  Dimension de corrélation : N/A")
                print(f"  Exposant de Lyapunov (approx) : {chaos_metrics['lyapunov_exponent']:.3f}" if chaos_metrics['lyapunov_exponent'] else "  Exposant de Lyapunov : N/A")
                print(f"  Entropie de Kolmogorov-Sinai : {chaos_metrics['kolmogorov_entropy']:.3f}" if chaos_metrics['kolmogorov_entropy'] else "  Entropie de Kolmogorov-Sinai : N/A")
                print(f"  Dimension fractale : {chaos_metrics['fractal_dimension']:.3f}" if chaos_metrics['fractal_dimension'] else "  Dimension fractale : N/A")
                print(f"  Force de l'attracteur : {chaos_metrics['attractor_strength']:.3f}")
                
                chaos_results[jour] = chaos_metrics
        
        return chaos_results


class CUSUMAnalyzer:
    """Analyse CUSUM (Cumulative Sum Control Chart)"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.results = {}
    
    def calculate_cusum(self, data, target_mean=None, h=5, k=0.5):
        """
        Calcule le CUSUM pour détecter les changements de moyenne
        
        Parameters:
        - data: série de données
        - target_mean: moyenne cible (si None, utilise la moyenne des données)
        - h: seuil de décision (défaut: 5)
        - k: paramètre de sensibilité (défaut: 0.5)
        """
        data = np.array(data)
        
        if target_mean is None:
            target_mean = np.mean(data)
        
        std = np.std(data)
        if std == 0:
            return None
        
        # Normaliser
        normalized = (data - target_mean) / std
        
        # Calculer CUSUM
        s_plus = np.zeros(len(normalized))
        s_minus = np.zeros(len(normalized))
        
        for i in range(1, len(normalized)):
            s_plus[i] = max(0, s_plus[i-1] + normalized[i] - k)
            s_minus[i] = max(0, s_minus[i-1] - normalized[i] - k)
        
        # Détecter les changements
        change_points_plus = np.where(s_plus > h)[0]
        change_points_minus = np.where(s_minus > h)[0]
        
        return {
            's_plus': s_plus,
            's_minus': s_minus,
            'change_points_plus': change_points_plus,
            'change_points_minus': change_points_minus,
            'target_mean': target_mean,
            'h': h,
            'k': k,
            'max_s_plus': np.max(s_plus),
            'max_s_minus': np.max(s_minus)
        }
    
    def analyze_cusum(self, df_processed):
        """Analyse CUSUM pour chaque numéro"""
        print("\n📈 ANALYSE CUSUM (Cumulative Sum Control Chart)")
        print("="*70)
        
        cusum_results = {}
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) < 20:
                continue
            
            print(f"\n📅 {jour.upper()}")
            
            # Analyser chaque numéro (1-50)
            number_cusum = {}
            
            for num in range(1, 51):
                # Créer une série temporelle : 1 si le numéro apparaît, 0 sinon
                series = []
                for idx, row in df_jour.iterrows():
                    appears = 0
                    for i in range(1, 6):
                        if row.get(f'Number {i}', 0) == num:
                            appears = 1
                            break
                    series.append(appears)
                
                if len(series) > 20:
                    cusum_result = self.calculate_cusum(series, target_mean=np.mean(series))
                    
                    if cusum_result and (len(cusum_result['change_points_plus']) > 0 or 
                                        len(cusum_result['change_points_minus']) > 0):
                        number_cusum[num] = {
                            'change_points': len(cusum_result['change_points_plus']) + len(cusum_result['change_points_minus']),
                            'max_s_plus': cusum_result['max_s_plus'],
                            'max_s_minus': cusum_result['max_s_minus'],
                            'mean_freq': np.mean(series)
                        }
            
            # Trier par nombre de changements détectés
            if number_cusum:
                sorted_cusum = sorted(number_cusum.items(), 
                                    key=lambda x: x[1]['change_points'], 
                                    reverse=True)
                
                print(f"  Top 10 numéros avec changements détectés :")
                for i, (num, data) in enumerate(sorted_cusum[:10], 1):
                    print(f"    {i:2d}. Numéro {num:2d} : {data['change_points']} changements "
                          f"(S+={data['max_s_plus']:.2f}, S-={data['max_s_minus']:.2f})")
                
                cusum_results[jour] = {
                    'all_results': number_cusum,
                    'top_changes': sorted_cusum[:10]
                }
        
        return cusum_results


class AssociationRulesAnalyzer:
    """Analyse des règles d'association avec Lift"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.results = {}
    
    def prepare_transaction_data(self, df_processed):
        """Prépare les données en format transactionnel"""
        transactions = {}
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) == 0:
                continue
            
            transaction_list = []
            for idx, row in df_jour.iterrows():
                transaction = set()
                # Ajouter les 5 numéros
                for i in range(1, 6):
                    num = row.get(f'Number {i}', 0)
                    if num > 0:
                        transaction.add(f'N{num}')
                # Ajouter les 2 étoiles
                for i in range(1, 3):
                    star = row.get(f'Star {i}', 0)
                    if star > 0:
                        transaction.add(f'S{star}')
                
                if len(transaction) >= 5:  # Au moins 5 éléments
                    transaction_list.append(transaction)
            
            transactions[jour] = transaction_list
        
        return transactions
    
    def analyze_association_rules(self, df_processed, min_support=0.01, min_confidence=0.3):
        """Analyse des règles d'association avec Lift"""
        print("\n🔗 ANALYSE DES RÈGLES D'ASSOCIATION (Lift)")
        print("="*70)
        
        transactions = self.prepare_transaction_data(df_processed)
        association_results = {}
        
        for jour in ['Mardi', 'Vendredi']:
            if jour not in transactions or len(transactions[jour]) < 50:
                continue
            
            print(f"\n📅 {jour.upper()} - {len(transactions[jour])} transactions")
            
            # Convertir en format one-hot
            all_items = set()
            for trans in transactions[jour]:
                all_items.update(trans)
            
            all_items = sorted(list(all_items))
            item_to_idx = {item: idx for idx, item in enumerate(all_items)}
            
            # Créer la matrice one-hot
            onehot_data = []
            for trans in transactions[jour]:
                row = [1 if item in trans else 0 for item in all_items]
                onehot_data.append(row)
            
            df_onehot = pd.DataFrame(onehot_data, columns=all_items)
            
            # Trouver les itemsets fréquents
            try:
                frequent_itemsets = apriori(df_onehot, min_support=min_support, 
                                           use_colnames=True, verbose=0)
                
                if len(frequent_itemsets) == 0:
                    print(f"  Aucun itemset fréquent trouvé avec min_support={min_support}")
                    continue
                
                # Générer les règles d'association
                rules = association_rules(frequent_itemsets, metric="lift", 
                                        min_threshold=1.0)
                
                if len(rules) == 0:
                    print(f"  Aucune règle trouvée avec min_confidence={min_confidence}")
                    continue
                
                # Filtrer par confidence
                rules = rules[rules['confidence'] >= min_confidence]
                
                # Trier par Lift décroissant
                rules = rules.sort_values('lift', ascending=False)
                
                print(f"\n  🏆 TOP 15 RÈGLES D'ASSOCIATION (par Lift)")
                print(f"  {'Antécédent':<30} {'Conséquent':<30} {'Support':<10} {'Confidence':<12} {'Lift':<10}")
                print("-" * 100)
                
                top_rules = []
                for idx, rule in rules.head(15).iterrows():
                    antecedent = ', '.join(list(rule['antecedents']))
                    consequent = ', '.join(list(rule['consequents']))
                    support = rule['support']
                    confidence = rule['confidence']
                    lift = rule['lift']
                    
                    print(f"  {antecedent[:28]:<30} {consequent[:28]:<30} "
                          f"{support:<10.4f} {confidence:<12.4f} {lift:<10.4f}")
                    
                    top_rules.append({
                        'antecedent': list(rule['antecedents']),
                        'consequent': list(rule['consequents']),
                        'support': support,
                        'confidence': confidence,
                        'lift': lift
                    })
                
                association_results[jour] = {
                    'rules': top_rules,
                    'n_rules': len(rules),
                    'max_lift': rules['lift'].max() if len(rules) > 0 else 0
                }
                
            except Exception as e:
                print(f"  ⚠️  Erreur lors de l'analyse : {e}")
                continue
        
        return association_results


def run_advanced_chaos_analysis(df_processed):
    """Lance toutes les analyses avancées"""
    results = {}
    
    # 1. Analyse 5D et Chaos
    chaos_analyzer = ChaosAnalysis5D(df_processed)
    chaos_results = chaos_analyzer.analyze_5d_chaos(df_processed)
    results['chaos'] = chaos_results
    
    # 2. Analyse CUSUM
    cusum_analyzer = CUSUMAnalyzer(df_processed)
    cusum_results = cusum_analyzer.analyze_cusum(df_processed)
    results['cusum'] = cusum_results
    
    # 3. Règles d'association
    association_analyzer = AssociationRulesAnalyzer(df_processed)
    association_results = association_analyzer.analyze_association_rules(df_processed)
    results['association'] = association_results
    
    return results


