"""
Script d'analyse des résultats Euromillions
Analyse les numéros les plus fréquents par jour de la semaine (mardi et vendredi)
+ Analyse scientifique avancée avec Machine Learning et IA
"""

import kagglehub
import pandas as pd
import numpy as np
import os
from pathlib import Path
from collections import Counter
from datetime import datetime
from advanced_analysis import AdvancedEuromillionsAnalyzer
from display_recommendations import display_advanced_results, display_global_recommendations
from chaos_analysis import run_advanced_chaos_analysis
from temporal_shocking_analysis import ShockingTemporalAnalysis, save_shocking_findings
from incredible_patterns_search import IncrediblePatternsSearch, save_incredible_findings
from strict_validation import StrictStatisticalValidation, save_proven_findings


def download_dataset():
    """Télécharge le dataset Euromillions depuis Kaggle"""
    print("Téléchargement du dataset Euromillions...")
    path = kagglehub.dataset_download("eduardosilva46/euromillions")
    print(f"Dataset téléchargé dans : {path}")
    return path


def load_data(dataset_path):
    """Charge les données depuis le dataset"""
    # Chercher le fichier CSV dans le dossier téléchargé
    csv_files = list(Path(dataset_path).glob("*.csv"))
    
    if not csv_files:
        raise FileNotFoundError("Aucun fichier CSV trouvé dans le dataset")
    
    # Prendre le premier fichier CSV trouvé
    csv_file = csv_files[0]
    print(f"Chargement du fichier : {csv_file}")
    
    df = pd.read_csv(csv_file)
    print(f"Nombre de tirages chargés : {len(df)}")
    print(f"Colonnes disponibles : {df.columns.tolist()}")
    
    return df


def parse_date(date_str):
    """Parse la date depuis différents formats possibles"""
    try:
        # Essayer différents formats de date
        for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%Y/%m/%d', '%d-%m-%Y']:
            try:
                return pd.to_datetime(date_str, format=fmt)
            except:
                continue
        # Si aucun format ne fonctionne, utiliser pandas auto-detect
        return pd.to_datetime(date_str)
    except:
        return None


def get_weekday_name(date):
    """Retourne le nom du jour de la semaine en français"""
    weekdays = {
        0: 'Lundi',
        1: 'Mardi',
        2: 'Mercredi',
        3: 'Jeudi',
        4: 'Vendredi',
        5: 'Samedi',
        6: 'Dimanche'
    }
    return weekdays.get(date.weekday(), 'Inconnu')


def analyze_numbers_by_weekday(df):
    """Analyse les numéros les plus fréquents par jour de la semaine"""
    # Identifier la colonne de date
    date_columns = [col for col in df.columns if 'date' in col.lower() or 'jour' in col.lower()]
    if not date_columns:
        # Essayer de trouver une colonne qui ressemble à une date
        for col in df.columns:
            sample = str(df[col].iloc[0]) if len(df) > 0 else ""
            if any(char in sample for char in ['/', '-']) and len(sample) > 5:
                date_columns = [col]
                break
    
    if not date_columns:
        raise ValueError("Impossible de trouver la colonne de date dans le dataset")
    
    date_col = date_columns[0]
    print(f"Utilisation de la colonne de date : {date_col}")
    
    # Convertir la date
    df['date_parsed'] = df[date_col].apply(parse_date)
    df = df.dropna(subset=['date_parsed'])
    
    # Ajouter le jour de la semaine
    df['jour_semaine'] = df['date_parsed'].apply(get_weekday_name)
    df['jour_num'] = df['date_parsed'].dt.weekday
    
    # Identifier les colonnes contenant les numéros
    number_columns = []
    for col in df.columns:
        if any(keyword in col.lower() for keyword in ['number', 'numero', 'num', 'ball', 'boule', 'chiffre']):
            # Exclure jour_num qui est le numéro du jour de la semaine
            if col != 'jour_num':
                number_columns.append(col)
    
    if not number_columns:
        # Essayer de trouver des colonnes numériques qui pourraient être des numéros
        numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
        # Exclure les colonnes de date et autres
        number_columns = [col for col in numeric_cols if col not in ['date_parsed', 'jour_num']]
        # Prendre les 5 premières colonnes numériques (généralement les 5 numéros principaux)
        number_columns = number_columns[:5]
    
    print(f"Colonnes de numéros identifiées : {number_columns}")
    
    # Analyser par jour de la semaine
    results = {}
    
    for jour in ['Mardi', 'Vendredi']:
        df_jour = df[df['jour_semaine'] == jour]
        print(f"\nNombre de tirages le {jour} : {len(df_jour)}")
        
        if len(df_jour) == 0:
            print(f"Aucun tirage trouvé pour le {jour}")
            results[jour] = {}
            continue
        
        # Compter tous les numéros pour ce jour
        all_numbers = []
        for col in number_columns:
            numbers = df_jour[col].dropna().astype(int).tolist()
            all_numbers.extend(numbers)
        
        # Compter les occurrences
        counter = Counter(all_numbers)
        results[jour] = counter
    
    return results, df


def analyze_stars_by_weekday(df):
    """Analyse les numéros étoiles les plus fréquents par jour de la semaine"""
    # Identifier la colonne de date
    date_columns = [col for col in df.columns if 'date' in col.lower() or 'jour' in col.lower()]
    if not date_columns:
        # Essayer de trouver une colonne qui ressemble à une date
        for col in df.columns:
            sample = str(df[col].iloc[0]) if len(df) > 0 else ""
            if any(char in sample for char in ['/', '-']) and len(sample) > 5:
                date_columns = [col]
                break
    
    if not date_columns:
        raise ValueError("Impossible de trouver la colonne de date dans le dataset")
    
    date_col = date_columns[0]
    print(f"\n⭐ Analyse des numéros étoiles - Utilisation de la colonne de date : {date_col}")
    
    # Convertir la date
    df['date_parsed'] = df[date_col].apply(parse_date)
    df = df.dropna(subset=['date_parsed'])
    
    # Ajouter le jour de la semaine
    df['jour_semaine'] = df['date_parsed'].apply(get_weekday_name)
    df['jour_num'] = df['date_parsed'].dt.weekday
    
    # Identifier les colonnes contenant les étoiles
    star_columns = []
    for col in df.columns:
        if any(keyword in col.lower() for keyword in ['star', 'etoile', 'étoile']):
            star_columns.append(col)
    
    if not star_columns:
        print("⚠️  Aucune colonne d'étoiles trouvée")
        return {}, df
    
    print(f"Colonnes d'étoiles identifiées : {star_columns}")
    
    # Analyser par jour de la semaine
    results = {}
    
    for jour in ['Mardi', 'Vendredi']:
        df_jour = df[df['jour_semaine'] == jour]
        print(f"\nNombre de tirages le {jour} : {len(df_jour)}")
        
        if len(df_jour) == 0:
            print(f"Aucun tirage trouvé pour le {jour}")
            results[jour] = {}
            continue
        
        # Compter toutes les étoiles pour ce jour
        all_stars = []
        for col in star_columns:
            stars = df_jour[col].dropna().astype(int).tolist()
            all_stars.extend(stars)
        
        # Compter les occurrences
        counter = Counter(all_stars)
        results[jour] = counter
    
    return results, df


def calculate_statistics(results, jour):
    """Calcule les statistiques avancées pour un jour donné"""
    if not results[jour]:
        return None
    
    counts = list(results[jour].values())
    total = sum(counts)
    mean = np.mean(counts)
    std = np.std(counts)
    cv = (std / mean * 100) if mean > 0 else 0
    
    # Numéros les moins fréquents
    sorted_asc = sorted(results[jour].items(), key=lambda x: x[1])
    
    return {
        'total': total,
        'mean': mean,
        'std': std,
        'cv': cv,
        'min_numbers': sorted_asc[:5],  # 5 moins fréquents
        'max_numbers': sorted(results[jour].items(), key=lambda x: x[1], reverse=True)[:10]  # 10 plus fréquents
    }


def display_results(results, prefix=""):
    """Affiche les résultats de l'analyse avec statistiques avancées"""
    print("\n" + "="*60)
    print(f"{prefix}RÉSULTATS DE L'ANALYSE EUROMILLIONS")
    print("="*60)
    
    stats_data = {}
    
    for jour in ['Mardi', 'Vendredi']:
        print(f"\n{prefix}📊 NUMÉROS LES PLUS FRÉQUENTS LE {jour.upper()}")
        print("-" * 60)
        
        if not results[jour]:
            print(f"Aucune donnée disponible pour le {jour}")
            continue
        
        # Calculer les statistiques
        stats = calculate_statistics(results, jour)
        stats_data[jour] = stats
        
        if not stats:
            continue
        
        # Trier par fréquence décroissante
        sorted_numbers = sorted(results[jour].items(), key=lambda x: x[1], reverse=True)
        total_tirages = stats['total']
        
        print(f"Top 10 des numéros les plus fréquents :")
        for i, (number, count) in enumerate(sorted_numbers[:10], 1):
            percentage = count / total_tirages * 100 if total_tirages > 0 else 0
            ecart_pct = ((count - stats['mean']) / stats['mean'] * 100) if stats['mean'] > 0 else 0
            print(f"  {i:2d}. Numéro {number:2d} : {count:3d} fois ({percentage:.2f}%) | Écart: {ecart_pct:+.1f}%")
        
        # Statistiques mathématiques
        print(f"\n📈 STATISTIQUES MATHÉMATIQUES")
        print(f"  Total d'occurrences : {total_tirages}")
        print(f"  Nombre de numéros uniques : {len(results[jour])}")
        print(f"  Moyenne théorique : {stats['mean']:.1f} occurrences/numéro")
        print(f"  Écart-type : {stats['std']:.2f}")
        print(f"  Coefficient de variation : {stats['cv']:.2f}%")
        
        # Numéros les moins fréquents
        print(f"\n  🔻 5 numéros les moins fréquents :")
        for i, (number, count) in enumerate(stats['min_numbers'], 1):
            percentage = count / total_tirages * 100 if total_tirages > 0 else 0
            ecart_pct = ((count - stats['mean']) / stats['mean'] * 100) if stats['mean'] > 0 else 0
            print(f"    {i}. Numéro {number:2d} : {count:3d} fois ({percentage:.2f}%) | Écart: {ecart_pct:+.1f}%")
    
    # Comparaison entre les jours
    if 'Mardi' in stats_data and 'Vendredi' in stats_data:
        print(f"\n" + "="*60)
        print("📊 COMPARAISON MARDI vs VENDREDI")
        print("="*60)
        mardi_stats = stats_data['Mardi']
        vendredi_stats = stats_data['Vendredi']
        
        diff_volume = ((vendredi_stats['total'] - mardi_stats['total']) / mardi_stats['total'] * 100)
        print(f"  Différence de volume : {diff_volume:+.1f}% (vendredi vs mardi)")
        
        # Numéros communs dans le top 10
        mardi_top10 = {num for num, _ in mardi_stats['max_numbers'][:10]}
        vendredi_top10 = {num for num, _ in vendredi_stats['max_numbers'][:10]}
        communs = mardi_top10.intersection(vendredi_top10)
        print(f"  Numéros communs dans le top 10 : {sorted(communs)}")
        
        # Comparaison des coefficients de variation
        print(f"  CV Mardi : {mardi_stats['cv']:.2f}%")
        print(f"  CV Vendredi : {vendredi_stats['cv']:.2f}%")
    
    return results, stats_data


def main():
    """Fonction principale"""
    print("="*60)
    print("ANALYSE EUROMILLIONS - NUMÉROS PAR JOUR DE LA SEMAINE")
    print("="*60)
    
    try:
        # Télécharger le dataset
        dataset_path = download_dataset()
        
        # Charger les données
        df = load_data(dataset_path)
        
        # Afficher un aperçu des données
        print("\nAperçu des données :")
        print(df.head())
        
        # Analyser les numéros par jour de la semaine
        results, df_processed = analyze_numbers_by_weekday(df)
        
        # Afficher les résultats
        results, stats_data = display_results(results)
        
        # Sauvegarder les résultats dans un fichier
        save_results(results, df_processed, stats_data)
        
        # Analyser les numéros étoiles
        print("\n" + "="*60)
        print("⭐ ANALYSE DES NUMÉROS ÉTOILES")
        print("="*60)
        stars_results, df_processed_stars = analyze_stars_by_weekday(df_processed)
        
        # Afficher les résultats des étoiles
        if stars_results:
            stars_results, stars_stats_data = display_results(stars_results, prefix="⭐ ")
            save_results(stars_results, df_processed_stars, stars_stats_data, filename="results_stars_analysis.txt")
        
        # ANALYSE SCIENTIFIQUE AVANCÉE
        print("\n" + "="*70)
        print("🚀 DÉMARRAGE DE L'ANALYSE SCIENTIFIQUE AVANCÉE")
        print("="*70)
        
        advanced_analyzer = AdvancedEuromillionsAnalyzer(df)
        advanced_results = advanced_analyzer.analyze()
        
        # Obtenir les recommandations
        recommendations = advanced_analyzer.get_recommendations()
        
        if recommendations:
            # Afficher les recommandations
            display_advanced_results(advanced_results, recommendations)
            display_global_recommendations(recommendations)
            
            # Sauvegarder les recommandations
            save_advanced_results(advanced_results, recommendations)
        
        # ANALYSE ULTRA-AVANCÉE : Chaos, CUSUM, Règles d'Association
        print("\n" + "="*70)
        print("🌌 DÉMARRAGE DE L'ANALYSE ULTRA-AVANCÉE")
        print("="*70)
        
        chaos_results = run_advanced_chaos_analysis(df_processed)
        
        # Sauvegarder les résultats du chaos
        save_chaos_results(chaos_results)
        
        # ANALYSE TEMPORELLE CHOQUANTE
        print("\n" + "="*70)
        print("🚨 DÉMARRAGE DE L'ANALYSE TEMPORELLE CHOQUANTE")
        print("="*70)
        
        shocking_analyzer = ShockingTemporalAnalysis(df)
        df_temporal = shocking_analyzer.prepare_temporal_features(df_processed)
        shocking_findings = shocking_analyzer.analyze_all_temporal(df_temporal)
        
        # Sauvegarder les découvertes choquantes
        save_shocking_findings(shocking_findings)
        
        # RECHERCHE EXHAUSTIVE DE PATTERNS INCROYABLES
        print("\n" + "="*70)
        print("Recherche exhaustive de patterns incroyables")
        print("="*70)
        
        incredible_searcher = IncrediblePatternsSearch(df)
        df_incredible = incredible_searcher.prepare_data(df_processed)
        incredible_findings = incredible_searcher.search_all_patterns(df_incredible)
        
        # Sauvegarder les découvertes incroyables
        n_incredible = save_incredible_findings(incredible_findings)
        
        if n_incredible > 0:
            print(f"\n{n_incredible} découvertes vraiment incroyables trouvées et vérifiées !")
        else:
            print("\nAucune découverte vraiment incroyable après vérification statistique stricte")
        
        # VALIDATION STATISTIQUE STRICTE AVEC PERMUTATION
        print("\n" + "="*70)
        print("VALIDATION STATISTIQUE STRICTE - TESTS DE PERMUTATION")
        print("="*70)
        print("Prouve que les découvertes ne peuvent pas être dues au hasard")
        print("Seuil : p < 0.0001% (0.000001) avec 10000 permutations")
        print("="*70)
        
        strict_validator = StrictStatisticalValidation(df)
        df_strict = strict_validator.prepare_data(df_processed)
        proven_findings = strict_validator.validate_all(df_strict)
        
        # Sauvegarder les découvertes prouvées
        n_proven = save_proven_findings(proven_findings)
        
        if n_proven > 0:
            print(f"\n{n_proven} découvertes STATISTIQUEMENT PROUVÉES (p < 0.0001%)")
        else:
            print("\nAucune découverte ne passe le test de permutation strict")
        
        print("\nAnalyse terminée avec succès !")
        
    except Exception as e:
        print(f"\n❌ Erreur lors de l'analyse : {e}")
        import traceback
        traceback.print_exc()
        raise


def save_results(results, df, stats_data=None, filename="results_analysis.txt"):
    """Sauvegarde les résultats dans un fichier texte"""
    output_file = filename
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("RÉSULTATS DE L'ANALYSE EUROMILLIONS\n")
        f.write("="*60 + "\n")
        f.write(f"Date de l'analyse : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for jour in ['Mardi', 'Vendredi']:
            f.write(f"\n📊 NUMÉROS LES PLUS FRÉQUENTS LE {jour.upper()}\n")
            f.write("-" * 60 + "\n")
            
            if not results[jour]:
                f.write(f"Aucune donnée disponible pour le {jour}\n")
                continue
            
            sorted_numbers = sorted(results[jour].items(), key=lambda x: x[1], reverse=True)
            total_tirages = sum(results[jour].values())
            
            f.write(f"Top 10 des numéros les plus fréquents :\n")
            for i, (number, count) in enumerate(sorted_numbers[:10], 1):
                percentage = count / total_tirages * 100
                if stats_data and jour in stats_data:
                    ecart_pct = ((count - stats_data[jour]['mean']) / stats_data[jour]['mean'] * 100) if stats_data[jour]['mean'] > 0 else 0
                    f.write(f"  {i:2d}. Numéro {number:2d} : {count:3d} fois ({percentage:.2f}%) | Écart: {ecart_pct:+.1f}%\n")
                else:
                    f.write(f"  {i:2d}. Numéro {number:2d} : {count:3d} fois ({percentage:.2f}%)\n")
            
            # Statistiques mathématiques
            if stats_data and jour in stats_data:
                stats = stats_data[jour]
                f.write(f"\n📈 STATISTIQUES MATHÉMATIQUES\n")
                f.write(f"  Total d'occurrences : {total_tirages}\n")
                f.write(f"  Nombre de numéros uniques : {len(results[jour])}\n")
                f.write(f"  Moyenne théorique : {stats['mean']:.1f} occurrences/numéro\n")
                f.write(f"  Écart-type : {stats['std']:.2f}\n")
                f.write(f"  Coefficient de variation : {stats['cv']:.2f}%\n")
                
                f.write(f"\n  🔻 5 numéros les moins fréquents :\n")
                for i, (number, count) in enumerate(stats['min_numbers'], 1):
                    percentage = count / total_tirages * 100
                    ecart_pct = ((count - stats['mean']) / stats['mean'] * 100) if stats['mean'] > 0 else 0
                    f.write(f"    {i}. Numéro {number:2d} : {count:3d} fois ({percentage:.2f}%) | Écart: {ecart_pct:+.1f}%\n")
            else:
                f.write(f"\n  Total d'occurrences : {total_tirages}\n")
                f.write(f"  Nombre de numéros uniques : {len(results[jour])}\n")
        
        # Comparaison
        if stats_data and 'Mardi' in stats_data and 'Vendredi' in stats_data:
            f.write(f"\n" + "="*60 + "\n")
            f.write("📊 COMPARAISON MARDI vs VENDREDI\n")
            f.write("="*60 + "\n")
            mardi_stats = stats_data['Mardi']
            vendredi_stats = stats_data['Vendredi']
            
            diff_volume = ((vendredi_stats['total'] - mardi_stats['total']) / mardi_stats['total'] * 100)
            f.write(f"  Différence de volume : {diff_volume:+.1f}% (vendredi vs mardi)\n")
            
            mardi_top10 = {num for num, _ in mardi_stats['max_numbers'][:10]}
            vendredi_top10 = {num for num, _ in vendredi_stats['max_numbers'][:10]}
            communs = mardi_top10.intersection(vendredi_top10)
            f.write(f"  Numéros communs dans le top 10 : {sorted(communs)}\n")
            f.write(f"  CV Mardi : {mardi_stats['cv']:.2f}%\n")
            f.write(f"  CV Vendredi : {vendredi_stats['cv']:.2f}%\n")
    
    print(f"\n📄 Résultats sauvegardés dans : {output_file}")


def save_advanced_results(advanced_results, recommendations):
    """Sauvegarde les résultats de l'analyse avancée"""
    output_file = "advanced_recommendations.txt"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("RECOMMANDATIONS SCIENTIFIQUES AVANCÉES - EUROMILLIONS\n")
        f.write("="*70 + "\n")
        f.write(f"Date de l'analyse : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for jour in ['Mardi', 'Vendredi']:
            if jour not in recommendations:
                continue
            
            f.write(f"\n{'='*70}\n")
            f.write(f"📅 {jour.upper()}\n")
            f.write(f"{'='*70}\n\n")
            
            rec = recommendations[jour]
            
            # Top recommandations
            f.write("🏆 TOP 10 RECOMMANDATIONS (Score Composite Multi-Critères)\n")
            f.write("-" * 70 + "\n")
            f.write(f"{'Rang':<6} {'Numéro':<8} {'Score Total':<12} {'Freq':<8} {'Z-Score':<10} {'Bayesian':<10}\n")
            f.write("-" * 70 + "\n")
            
            for i, item in enumerate(rec['top_recommendations'], 1):
                f.write(f"{i:<6} {item['numero']:<8} {item['score_total']:<12.2f} "
                       f"{item['freq_component']:<8.2f} {item['z_component']:<10.2f} "
                       f"{item['bayesian_component']:<10.2f}\n")
            
            # Prédictions
            if rec.get('predictions_ml'):
                f.write(f"\n🤖 PRÉDICTIONS MACHINE LEARNING (Ensemble)\n")
                f.write(f"   Numéros prédits : {rec['predictions_ml']}\n")
            
            if rec.get('predictions_nn'):
                f.write(f"\n🧠 PRÉDICTIONS RÉSEAUX DE NEURONES\n")
                f.write(f"   Numéros prédits : {rec['predictions_nn']}\n")
            
            # Tests statistiques
            if jour in advanced_results.get('test_results', {}):
                tests = advanced_results['test_results'][jour]
                f.write(f"\n🔬 TESTS STATISTIQUES\n")
                f.write(f"   Chi² (uniformité) : {tests['chi2']:.2f} (p={tests['chi2_pvalue']:.4f})\n")
                f.write(f"   Kolmogorov-Smirnov : {tests['ks_stat']:.4f} (p={tests['ks_pvalue']:.4f})\n")
                if tests.get('normality_pvalue'):
                    f.write(f"   Test de normalité : p={tests['normality_pvalue']:.4f}\n")
            
            # Métriques
            if jour in advanced_results.get('metrics', {}):
                metrics = advanced_results['metrics'][jour]
                f.write(f"\n📊 MÉTRIQUES STATISTIQUES\n")
                f.write(f"   Skewness : {metrics['skewness']:.3f}\n")
                f.write(f"   Kurtosis : {metrics['kurtosis']:.3f}\n")
                f.write(f"   Entropie normalisée : {metrics['normalized_entropy']:.3f}\n")
                f.write(f"   Coefficient de variation : {metrics['cv']:.3f}\n")
        
        # Recommandations globales
        f.write(f"\n\n{'='*70}\n")
        f.write("🌍 RECOMMANDATIONS GLOBALES\n")
        f.write("="*70 + "\n")
        
        global_scores = {}
        for jour, rec in recommendations.items():
            for item in rec['top_recommendations']:
                num = item['numero']
                if num not in global_scores:
                    global_scores[num] = {'total_score': 0, 'count': 0}
                global_scores[num]['total_score'] += item['score_total']
                global_scores[num]['count'] += 1
        
        for num in global_scores:
            global_scores[num]['avg_score'] = global_scores[num]['total_score'] / global_scores[num]['count']
        
        sorted_global = sorted(global_scores.items(), key=lambda x: x[1]['avg_score'], reverse=True)
        
        f.write(f"\n🏆 TOP 15 NUMÉROS GLOBAUX\n")
        f.write("-" * 70 + "\n")
        f.write(f"{'Rang':<6} {'Numéro':<8} {'Score Moyen':<15}\n")
        f.write("-" * 70 + "\n")
        
        for i, (num, data) in enumerate(sorted_global[:15], 1):
            f.write(f"{i:<6} {num:<8} {data['avg_score']:<15.2f}\n")
    
    print(f"📄 Recommandations avancées sauvegardées dans : {output_file}")


def save_chaos_results(chaos_results):
    """Sauvegarde les résultats de l'analyse chaos/CUSUM/association"""
    output_file = "chaos_analysis_results.txt"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("ANALYSE ULTRA-AVANCÉE : CHAOS 5D, CUSUM, RÈGLES D'ASSOCIATION\n")
        f.write("="*70 + "\n")
        f.write(f"Date de l'analyse : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        # Chaos
        if 'chaos' in chaos_results:
            f.write("\n" + "="*70 + "\n")
            f.write("🌌 ANALYSE DE L'ESPACE 5D - THÉORIE DU CHAOS\n")
            f.write("="*70 + "\n")
            
            for jour, metrics in chaos_results['chaos'].items():
                f.write(f"\n📊 {jour.upper()}\n")
                f.write("-" * 70 + "\n")
                if metrics.get('correlation_dimension'):
                    f.write(f"  Dimension de corrélation : {metrics['correlation_dimension']:.3f}\n")
                if metrics.get('lyapunov_exponent'):
                    f.write(f"  Exposant de Lyapunov (approx) : {metrics['lyapunov_exponent']:.3f}\n")
                if metrics.get('kolmogorov_entropy'):
                    f.write(f"  Entropie de Kolmogorov-Sinai : {metrics['kolmogorov_entropy']:.3f}\n")
                if metrics.get('fractal_dimension'):
                    f.write(f"  Dimension fractale : {metrics['fractal_dimension']:.3f}\n")
                f.write(f"  Force de l'attracteur : {metrics['attractor_strength']:.3f}\n")
        
        # CUSUM
        if 'cusum' in chaos_results:
            f.write("\n\n" + "="*70 + "\n")
            f.write("📈 ANALYSE CUSUM (Cumulative Sum Control Chart)\n")
            f.write("="*70 + "\n")
            
            for jour, data in chaos_results['cusum'].items():
                f.write(f"\n📅 {jour.upper()}\n")
                f.write("-" * 70 + "\n")
                if 'top_changes' in data:
                    f.write("  Top 10 numéros avec changements détectés :\n")
                    for i, (num, metrics) in enumerate(data['top_changes'], 1):
                        f.write(f"    {i:2d}. Numéro {num:2d} : {metrics['change_points']} changements "
                               f"(S+={metrics['max_s_plus']:.2f}, S-={metrics['max_s_minus']:.2f})\n")
        
        # Association Rules
        if 'association' in chaos_results:
            f.write("\n\n" + "="*70 + "\n")
            f.write("🔗 ANALYSE DES RÈGLES D'ASSOCIATION (Lift)\n")
            f.write("="*70 + "\n")
            
            for jour, data in chaos_results['association'].items():
                f.write(f"\n📅 {jour.upper()}\n")
                f.write("-" * 70 + "\n")
                if 'rules' in data:
                    f.write(f"  Nombre total de règles : {data['n_rules']}\n")
                    f.write(f"  Lift maximum : {data['max_lift']:.4f}\n\n")
                    f.write("  Top 15 règles d'association (par Lift) :\n")
                    f.write(f"  {'Antécédent':<30} {'Conséquent':<30} {'Support':<10} {'Confidence':<12} {'Lift':<10}\n")
                    f.write("-" * 100 + "\n")
                    
                    for rule in data['rules'][:15]:
                        antecedent = ', '.join(rule['antecedent'])
                        consequent = ', '.join(rule['consequent'])
                        f.write(f"  {antecedent[:28]:<30} {consequent[:28]:<30} "
                               f"{rule['support']:<10.4f} {rule['confidence']:<12.4f} {rule['lift']:<10.4f}\n")
    
    print(f"📄 Résultats chaos/CUSUM/association sauvegardés dans : {output_file}")


if __name__ == "__main__":
    main()

