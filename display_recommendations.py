"""
Affichage des recommandations scientifiques
"""

def display_advanced_results(analyzer_results, recommendations):
    """Affiche les résultats de l'analyse avancée"""
    print("\n" + "="*70)
    print("🎯 RECOMMANDATIONS FINALES - NUMÉROS À JOUER")
    print("="*70)
    
    for jour in ['Mardi', 'Vendredi']:
        if jour not in recommendations:
            continue
        
        print(f"\n{'='*70}")
        print(f"📅 {jour.upper()}")
        print(f"{'='*70}")
        
        rec = recommendations[jour]
        
        # Top recommandations basées sur le score composite
        print(f"\n🏆 TOP 10 RECOMMANDATIONS (Score Composite Multi-Critères)")
        print("-" * 70)
        print(f"{'Rang':<6} {'Numéro':<8} {'Score Total':<12} {'Freq':<8} {'Z-Score':<10} {'Bayesian':<10}")
        print("-" * 70)
        
        for i, item in enumerate(rec['top_recommendations'], 1):
            print(f"{i:<6} {item['numero']:<8} {item['score_total']:<12.2f} "
                  f"{item['freq_component']:<8.2f} {item['z_component']:<10.2f} "
                  f"{item['bayesian_component']:<10.2f}")
        
        # Prédictions ML
        if rec.get('predictions_ml'):
            print(f"\n🤖 PRÉDICTIONS MACHINE LEARNING (Ensemble)")
            print(f"   Numéros prédits : {rec['predictions_ml']}")
        
        if rec.get('predictions_nn'):
            print(f"\n🧠 PRÉDICTIONS RÉSEAUX DE NEURONES")
            print(f"   Numéros prédits : {rec['predictions_nn']}")
        
        # Recommandations étoiles
        if rec.get('stars_recommendations'):
            print(f"\n⭐ TOP 5 RECOMMANDATIONS ÉTOILES (Score Composite)")
            print("-" * 70)
            print(f"{'Rang':<6} {'Numéro':<8} {'Score Total':<12} {'Freq':<8} {'Z-Score':<10} {'Bayesian':<10}")
            print("-" * 70)
            
            for i, item in enumerate(rec['stars_recommendations'], 1):
                print(f"{i:<6} {item['numero']:<8} {item['score_total']:<12.2f} "
                      f"{item['freq_component']:<8.2f} {item['z_component']:<10.2f} "
                      f"{item['bayesian_component']:<10.2f}")
        
        # Tests statistiques
        if jour in analyzer_results.get('test_results', {}):
            tests = analyzer_results['test_results'][jour]
            print(f"\n🔬 TESTS STATISTIQUES")
            print(f"   Chi² (uniformité) : {tests['chi2']:.2f} (p={tests['chi2_pvalue']:.4f})")
            print(f"   Kolmogorov-Smirnov : {tests['ks_stat']:.4f} (p={tests['ks_pvalue']:.4f})")
            if tests.get('normality_pvalue'):
                print(f"   Test de normalité : p={tests['normality_pvalue']:.4f}")
        
        # Métriques
        if jour in analyzer_results.get('metrics', {}):
            metrics = analyzer_results['metrics'][jour]
            print(f"\n📊 MÉTRIQUES STATISTIQUES (Numéros principaux)")
            print(f"   Skewness : {metrics['skewness']:.3f}")
            print(f"   Kurtosis : {metrics['kurtosis']:.3f}")
            print(f"   Entropie normalisée : {metrics['normalized_entropy']:.3f}")
            print(f"   Coefficient de variation : {metrics['cv']:.3f}")
        
        # Métriques étoiles
        if jour in analyzer_results.get('stars_metrics', {}):
            stars_metrics = analyzer_results['stars_metrics'][jour]
            print(f"\n⭐ MÉTRIQUES STATISTIQUES (Numéros étoiles)")
            print(f"   Skewness : {stars_metrics['skewness']:.3f}")
            print(f"   Kurtosis : {stars_metrics['kurtosis']:.3f}")
            print(f"   Entropie normalisée : {stars_metrics['normalized_entropy']:.3f}")
            print(f"   Coefficient de variation : {stars_metrics['cv']:.3f}")


def display_global_recommendations(recommendations):
    """Affiche les recommandations globales (tous jours confondus)"""
    print("\n" + "="*70)
    print("🌍 RECOMMANDATIONS GLOBALES")
    print("="*70)
    
    # Combiner les scores de tous les jours
    global_scores = {}
    
    for jour, rec in recommendations.items():
        for item in rec['top_recommendations']:
            num = item['numero']
            if num not in global_scores:
                global_scores[num] = {
                    'total_score': 0,
                    'count': 0,
                    'days': []
                }
            global_scores[num]['total_score'] += item['score_total']
            global_scores[num]['count'] += 1
            global_scores[num]['days'].append(jour)
    
    # Calculer la moyenne
    for num in global_scores:
        global_scores[num]['avg_score'] = global_scores[num]['total_score'] / global_scores[num]['count']
    
    # Trier
    sorted_global = sorted(global_scores.items(), key=lambda x: x[1]['avg_score'], reverse=True)
    
    print(f"\n🏆 TOP 15 NUMÉROS GLOBAUX (Tous jours confondus)")
    print("-" * 70)
    print(f"{'Rang':<6} {'Numéro':<8} {'Score Moyen':<15} {'Jours':<20}")
    print("-" * 70)
    
    for i, (num, data) in enumerate(sorted_global[:15], 1):
        jours_str = ', '.join(data['days'])
        print(f"{i:<6} {num:<8} {data['avg_score']:<15.2f} {jours_str:<20}")

