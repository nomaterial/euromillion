"""
Analyse temporelle pour trouver des différences CHOQUANTES
par mois, trimestres, années, saisons, etc.
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import chi2_contingency, kruskal, mannwhitneyu
from collections import Counter, defaultdict
import warnings
warnings.filterwarnings('ignore')


class ShockingTemporalAnalysis:
    """Analyse temporelle pour détecter des patterns choquants"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.shocking_findings = []
    
    def prepare_temporal_features(self, df):
        """Prépare les features temporelles"""
        df = df.copy()
        df['date_parsed'] = pd.to_datetime(df['Date'])
        df['mois'] = df['date_parsed'].dt.month
        df['annee'] = df['date_parsed'].dt.year
        df['trimestre'] = df['date_parsed'].dt.quarter
        df['semaine_annee'] = df['date_parsed'].dt.isocalendar().week
        df['jour_mois'] = df['date_parsed'].dt.day
        
        # Saisons
        df['saison'] = df['mois'].apply(lambda x: 
            'Hiver' if x in [12, 1, 2] else
            'Printemps' if x in [3, 4, 5] else
            'Été' if x in [6, 7, 8] else 'Automne'
        )
        
        # Décennies
        df['decennie'] = (df['annee'] // 10) * 10
        
        # Tranches de 5 ans
        df['tranche_5ans'] = (df['annee'] // 5) * 5
        
        return df
    
    def find_shocking_differences_by_month(self, df_processed):
        """Trouve les différences choquantes par mois"""
        print("\n" + "="*70)
        print("🔍 ANALYSE PAR MOIS - RECHERCHE DE DIFFÉRENCES CHOQUANTES")
        print("="*70)
        
        shocking = []
        
        for num in range(1, 51):
            # Compter les occurrences par mois
            monthly_counts = defaultdict(int)
            monthly_totals = defaultdict(int)
            
            for idx, row in df_processed.iterrows():
                mois = row['mois']
                monthly_totals[mois] += 1
                
                for i in range(1, 6):
                    if row.get(f'Number {i}', 0) == num:
                        monthly_counts[mois] += 1
                        break
            
            if len(monthly_counts) < 3:
                continue
            
            # Calculer les fréquences
            monthly_freqs = {}
            for mois in range(1, 13):
                if monthly_totals[mois] > 0:
                    monthly_freqs[mois] = monthly_counts[mois] / monthly_totals[mois]
                else:
                    monthly_freqs[mois] = 0
            
            # Test statistique : Chi²
            observed = [monthly_counts.get(m, 0) for m in range(1, 13)]
            expected = [sum(observed) / 12] * 12
            expected = [max(1, e) for e in expected]  # Éviter division par zéro
            
            if sum(observed) > 20:  # Minimum d'observations
                chi2, p_value = stats.chisquare(observed, f_exp=expected)
                
                # Trouver les mois avec les plus grandes différences
                max_freq = max(monthly_freqs.values())
                min_freq = min([f for f in monthly_freqs.values() if f > 0])
                max_mois = [m for m, f in monthly_freqs.items() if f == max_freq][0]
                min_mois = [m for m, f in monthly_freqs.items() if f == min_freq][0]
                
                ratio = max_freq / (min_freq + 1e-10)
                
                # Seuil choquant : p < 0.01 ET ratio > 2.0
                if p_value < 0.01 and ratio > 2.0:
                    shocking.append({
                        'type': 'Mois',
                        'numero': num,
                        'p_value': p_value,
                        'chi2': chi2,
                        'max_mois': max_mois,
                        'min_mois': min_mois,
                        'max_freq': max_freq,
                        'min_freq': min_freq,
                        'ratio': ratio,
                        'monthly_freqs': monthly_freqs
                    })
        
        # Trier par p-value et ratio
        shocking.sort(key=lambda x: (x['p_value'], -x['ratio']))
        
        if shocking:
            print(f"\n🚨 {len(shocking)} DIFFÉRENCES CHOQUANTES TROUVÉES PAR MOIS !")
            print("-" * 70)
            for i, finding in enumerate(shocking[:10], 1):
                mois_noms = ['', 'Jan', 'Fév', 'Mar', 'Avr', 'Mai', 'Jun', 
                            'Jul', 'Aoû', 'Sep', 'Oct', 'Nov', 'Déc']
                print(f"\n{i}. Numéro {finding['numero']:2d}")
                print(f"   🔥 Ratio choquant : {finding['ratio']:.2f}x")
                print(f"   📊 Max en {mois_noms[finding['max_mois']]} : {finding['max_freq']:.2%}")
                print(f"   📉 Min en {mois_noms[finding['min_mois']]} : {finding['min_freq']:.2%}")
                print(f"   📈 Chi² = {finding['chi2']:.2f}, p = {finding['p_value']:.6f}")
        else:
            print("\n⚠️  Aucune différence choquante trouvée par mois")
        
        return shocking
    
    def find_shocking_differences_by_quarter(self, df_processed):
        """Trouve les différences choquantes par trimestre"""
        print("\n" + "="*70)
        print("🔍 ANALYSE PAR TRIMESTRE - RECHERCHE DE DIFFÉRENCES CHOQUANTES")
        print("="*70)
        
        shocking = []
        
        for num in range(1, 51):
            quarterly_counts = defaultdict(int)
            quarterly_totals = defaultdict(int)
            
            for idx, row in df_processed.iterrows():
                trimestre = row['trimestre']
                quarterly_totals[trimestre] += 1
                
                for i in range(1, 6):
                    if row.get(f'Number {i}', 0) == num:
                        quarterly_counts[trimestre] += 1
                        break
            
            if len(quarterly_counts) < 2:
                continue
            
            # Test Kruskal-Wallis (non-paramétrique)
            groups = []
            for q in [1, 2, 3, 4]:
                group = []
                for idx, row in df_processed.iterrows():
                    if row['trimestre'] == q:
                        appears = 0
                        for i in range(1, 6):
                            if row.get(f'Number {i}', 0) == num:
                                appears = 1
                                break
                        group.append(appears)
                if len(group) > 10:
                    groups.append(group)
            
            if len(groups) >= 3 and all(len(g) > 10 for g in groups):
                try:
                    h_stat, p_value = kruskal(*groups)
                    
                    # Calculer les fréquences
                    quarterly_freqs = {}
                    for q in [1, 2, 3, 4]:
                        if quarterly_totals[q] > 0:
                            quarterly_freqs[q] = quarterly_counts[q] / quarterly_totals[q]
                        else:
                            quarterly_freqs[q] = 0
                    
                    max_freq = max(quarterly_freqs.values())
                    min_freq = min([f for f in quarterly_freqs.values() if f > 0])
                    ratio = max_freq / (min_freq + 1e-10)
                    
                    if p_value < 0.005 and ratio > 1.8:
                        shocking.append({
                            'type': 'Trimestre',
                            'numero': num,
                            'p_value': p_value,
                            'h_stat': h_stat,
                            'ratio': ratio,
                            'quarterly_freqs': quarterly_freqs
                        })
                except:
                    pass
        
        shocking.sort(key=lambda x: (x['p_value'], -x['ratio']))
        
        if shocking:
            print(f"\n🚨 {len(shocking)} DIFFÉRENCES CHOQUANTES TROUVÉES PAR TRIMESTRE !")
            print("-" * 70)
            for i, finding in enumerate(shocking[:10], 1):
                print(f"\n{i}. Numéro {finding['numero']:2d}")
                print(f"   🔥 Ratio choquant : {finding['ratio']:.2f}x")
                print(f"   📊 Fréquences par trimestre :")
                for q, freq in finding['quarterly_freqs'].items():
                    print(f"      T{q} : {freq:.2%}")
                print(f"   📈 H-stat = {finding['h_stat']:.2f}, p = {finding['p_value']:.6f}")
        else:
            print("\n⚠️  Aucune différence choquante trouvée par trimestre")
        
        return shocking
    
    def find_shocking_differences_by_season(self, df_processed):
        """Trouve les différences choquantes par saison"""
        print("\n" + "="*70)
        print("🔍 ANALYSE PAR SAISON - RECHERCHE DE DIFFÉRENCES CHOQUANTES")
        print("="*70)
        
        shocking = []
        saisons = ['Hiver', 'Printemps', 'Été', 'Automne']
        
        for num in range(1, 51):
            seasonal_counts = defaultdict(int)
            seasonal_totals = defaultdict(int)
            
            for idx, row in df_processed.iterrows():
                saison = row['saison']
                seasonal_totals[saison] += 1
                
                for i in range(1, 6):
                    if row.get(f'Number {i}', 0) == num:
                        seasonal_counts[saison] += 1
                        break
            
            if len(seasonal_counts) < 2:
                continue
            
            # Test Chi²
            observed = [seasonal_counts.get(s, 0) for s in saisons]
            expected = [sum(observed) / len(saisons)] * len(saisons)
            expected = [max(1, e) for e in expected]
            
            if sum(observed) > 20:
                chi2, p_value = stats.chisquare(observed, f_exp=expected)
                
                seasonal_freqs = {}
                for s in saisons:
                    if seasonal_totals[s] > 0:
                        seasonal_freqs[s] = seasonal_counts[s] / seasonal_totals[s]
                    else:
                        seasonal_freqs[s] = 0
                
                max_freq = max(seasonal_freqs.values())
                min_freq = min([f for f in seasonal_freqs.values() if f > 0])
                max_saison = [s for s, f in seasonal_freqs.items() if f == max_freq][0]
                min_saison = [s for s, f in seasonal_freqs.items() if f == min_freq][0]
                ratio = max_freq / (min_freq + 1e-10)
                
                if p_value < 0.01 and ratio > 1.8:
                    shocking.append({
                        'type': 'Saison',
                        'numero': num,
                        'p_value': p_value,
                        'chi2': chi2,
                        'max_saison': max_saison,
                        'min_saison': min_saison,
                        'ratio': ratio,
                        'seasonal_freqs': seasonal_freqs
                    })
        
        shocking.sort(key=lambda x: (x['p_value'], -x['ratio']))
        
        if shocking:
            print(f"\n🚨 {len(shocking)} DIFFÉRENCES CHOQUANTES TROUVÉES PAR SAISON !")
            print("-" * 70)
            for i, finding in enumerate(shocking[:10], 1):
                print(f"\n{i}. Numéro {finding['numero']:2d}")
                print(f"   🔥 Ratio choquant : {finding['ratio']:.2f}x")
                print(f"   📊 Max en {finding['max_saison']} : {finding['seasonal_freqs'][finding['max_saison']]:.2%}")
                print(f"   📉 Min en {finding['min_saison']} : {finding['seasonal_freqs'][finding['min_saison']]:.2%}")
                print(f"   📈 Chi² = {finding['chi2']:.2f}, p = {finding['p_value']:.6f}")
        else:
            print("\n⚠️  Aucune différence choquante trouvée par saison")
        
        return shocking
    
    def find_shocking_differences_by_period(self, df_processed):
        """Trouve les différences choquantes par période (tranches de 5 ans)"""
        print("\n" + "="*70)
        print("🔍 ANALYSE PAR PÉRIODE (tranches de 5 ans) - RECHERCHE DE DIFFÉRENCES CHOQUANTES")
        print("="*70)
        
        shocking = []
        
        # Obtenir les tranches disponibles
        tranches = sorted(df_processed['tranche_5ans'].unique())
        
        for num in range(1, 51):
            period_counts = defaultdict(int)
            period_totals = defaultdict(int)
            
            for idx, row in df_processed.iterrows():
                tranche = row['tranche_5ans']
                period_totals[tranche] += 1
                
                for i in range(1, 6):
                    if row.get(f'Number {i}', 0) == num:
                        period_counts[tranche] += 1
                        break
            
            if len(period_counts) < 2:
                continue
            
            # Test Chi²
            observed = [period_counts.get(t, 0) for t in tranches]
            expected = [sum(observed) / len(tranches)] * len(tranches)
            expected = [max(1, e) for e in expected]
            
            if sum(observed) > 30:
                chi2, p_value = stats.chisquare(observed, f_exp=expected)
                
                period_freqs = {}
                for t in tranches:
                    if period_totals[t] > 0:
                        period_freqs[t] = period_counts[t] / period_totals[t]
                    else:
                        period_freqs[t] = 0
                
                max_freq = max(period_freqs.values())
                min_freq = min([f for f in period_freqs.values() if f > 0])
                max_period = [t for t, f in period_freqs.items() if f == max_freq][0]
                min_period = [t for t, f in period_freqs.items() if f == min_freq][0]
                ratio = max_freq / (min_freq + 1e-10)
                
                if p_value < 0.005 and ratio > 2.0:
                    shocking.append({
                        'type': 'Période',
                        'numero': num,
                        'p_value': p_value,
                        'chi2': chi2,
                        'max_period': max_period,
                        'min_period': min_period,
                        'ratio': ratio,
                        'period_freqs': period_freqs
                    })
        
        shocking.sort(key=lambda x: (x['p_value'], -x['ratio']))
        
        if shocking:
            print(f"\n🚨 {len(shocking)} DIFFÉRENCES CHOQUANTES TROUVÉES PAR PÉRIODE !")
            print("-" * 70)
            for i, finding in enumerate(shocking[:10], 1):
                print(f"\n{i}. Numéro {finding['numero']:2d}")
                print(f"   🔥 Ratio choquant : {finding['ratio']:.2f}x")
                print(f"   📊 Max en {finding['max_period']}-{finding['max_period']+4} : {max(finding['period_freqs'].values()):.2%}")
                print(f"   📉 Min en {finding['min_period']}-{finding['min_period']+4} : {min([f for f in finding['period_freqs'].values() if f > 0]):.2%}")
                print(f"   📈 Chi² = {finding['chi2']:.2f}, p = {finding['p_value']:.6f}")
        else:
            print("\n⚠️  Aucune différence choquante trouvée par période")
        
        return shocking
    
    def find_shocking_differences_by_week_of_year(self, df_processed):
        """Trouve les différences choquantes par semaine de l'année"""
        print("\n" + "="*70)
        print("🔍 ANALYSE PAR SEMAINE DE L'ANNÉE - RECHERCHE DE DIFFÉRENCES CHOQUANTES")
        print("="*70)
        
        shocking = []
        
        # Grouper par tranches de 4 semaines (environ 1 mois)
        for num in range(1, 51):
            week_groups = defaultdict(lambda: {'count': 0, 'total': 0})
            
            for idx, row in df_processed.iterrows():
                semaine = row['semaine_annee']
                group = (semaine - 1) // 4  # Groupes de 4 semaines
                week_groups[group]['total'] += 1
                
                for i in range(1, 6):
                    if row.get(f'Number {i}', 0) == num:
                        week_groups[group]['count'] += 1
                        break
            
            if len(week_groups) < 3:
                continue
            
            # Test Kruskal-Wallis
            groups = []
            for g in sorted(week_groups.keys()):
                group_data = []
                for idx, row in df_processed.iterrows():
                    semaine = row['semaine_annee']
                    if (semaine - 1) // 4 == g:
                        appears = 0
                        for i in range(1, 6):
                            if row.get(f'Number {i}', 0) == num:
                                appears = 1
                                break
                        group_data.append(appears)
                if len(group_data) > 10:
                    groups.append(group_data)
            
            if len(groups) >= 3 and all(len(g) > 10 for g in groups):
                try:
                    h_stat, p_value = kruskal(*groups)
                    
                    week_freqs = {}
                    for g, data in week_groups.items():
                        if data['total'] > 0:
                            week_freqs[g] = data['count'] / data['total']
                    
                    if len(week_freqs) > 0:
                        max_freq = max(week_freqs.values())
                        min_freq = min([f for f in week_freqs.values() if f > 0])
                        ratio = max_freq / (min_freq + 1e-10)
                        
                        if p_value < 0.01 and ratio > 2.5:
                            shocking.append({
                                'type': 'Semaine',
                                'numero': num,
                                'p_value': p_value,
                                'h_stat': h_stat,
                                'ratio': ratio,
                                'week_freqs': week_freqs
                            })
                except:
                    pass
        
        shocking.sort(key=lambda x: (x['p_value'], -x['ratio']))
        
        if shocking:
            print(f"\n🚨 {len(shocking)} DIFFÉRENCES CHOQUANTES TROUVÉES PAR SEMAINE !")
            print("-" * 70)
            for i, finding in enumerate(shocking[:5], 1):
                print(f"\n{i}. Numéro {finding['numero']:2d}")
                print(f"   🔥 Ratio choquant : {finding['ratio']:.2f}x")
                print(f"   📈 H-stat = {finding['h_stat']:.2f}, p = {finding['p_value']:.6f}")
        else:
            print("\n⚠️  Aucune différence choquante trouvée par semaine")
        
        return shocking
    
    def analyze_all_temporal(self, df_processed):
        """Lance toutes les analyses temporelles"""
        all_findings = []
        
        # Analyses
        findings_month = self.find_shocking_differences_by_month(df_processed)
        findings_quarter = self.find_shocking_differences_by_quarter(df_processed)
        findings_season = self.find_shocking_differences_by_season(df_processed)
        findings_period = self.find_shocking_differences_by_period(df_processed)
        findings_week = self.find_shocking_differences_by_week_of_year(df_processed)
        
        all_findings = {
            'month': findings_month,
            'quarter': findings_quarter,
            'season': findings_season,
            'period': findings_period,
            'week': findings_week
        }
        
        # Résumé global
        total_shocking = sum(len(f) for f in all_findings.values())
        
        print("\n" + "="*70)
        print("📊 RÉSUMÉ GLOBAL DES DÉCOUVERTES CHOQUANTES")
        print("="*70)
        print(f"🚨 Total de différences choquantes trouvées : {total_shocking}")
        print(f"   - Par mois : {len(findings_month)}")
        print(f"   - Par trimestre : {len(findings_quarter)}")
        print(f"   - Par saison : {len(findings_season)}")
        print(f"   - Par période (5 ans) : {len(findings_period)}")
        print(f"   - Par semaine : {len(findings_week)}")
        
        return all_findings


def save_shocking_findings(all_findings):
    """Sauvegarde les découvertes choquantes"""
    from datetime import datetime
    
    output_file = "shocking_temporal_findings.txt"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("DÉCOUVERTES CHOQUANTES - ANALYSE TEMPORELLE\n")
        f.write("="*70 + "\n")
        f.write(f"Date de l'analyse : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for analysis_type, findings in all_findings.items():
            if findings:
                f.write(f"\n{'='*70}\n")
                f.write(f"🔍 {analysis_type.upper()}\n")
                f.write(f"{'='*70}\n\n")
                
                for i, finding in enumerate(findings[:15], 1):
                    f.write(f"{i}. Numéro {finding['numero']:2d}\n")
                    f.write(f"   Ratio : {finding['ratio']:.2f}x\n")
                    f.write(f"   p-value : {finding['p_value']:.6f}\n")
                    if 'monthly_freqs' in finding:
                        f.write(f"   Fréquences mensuelles : {finding['monthly_freqs']}\n")
                    f.write("\n")
    
    print(f"\n📄 Découvertes choquantes sauvegardées dans : {output_file}")


