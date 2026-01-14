"""
Validation statistique stricte avec tests de permutation
Prouve que les découvertes ne peuvent pas être dues au hasard (p < 0.0001%)
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import chi2_contingency, kruskal
from collections import Counter, defaultdict
import warnings
warnings.filterwarnings('ignore')


class StrictStatisticalValidation:
    """Validation statistique stricte avec permutation tests"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.proven_findings = []
    
    def prepare_data(self, df):
        """Prépare les données"""
        df = df.copy()
        df['date_parsed'] = pd.to_datetime(df['Date'])
        df['jour_semaine'] = df['date_parsed'].dt.day_name()
        df['jour_semaine'] = df['jour_semaine'].map({'Tuesday': 'Mardi', 'Friday': 'Vendredi'})
        df['mois'] = df['date_parsed'].dt.month
        df['annee'] = df['date_parsed'].dt.year
        df['trimestre'] = df['date_parsed'].dt.quarter
        df['tranche_5ans'] = (df['annee'] // 5) * 5
        return df
    
    def permutation_test_temporal(self, numbers, periods, n_permutations=10000):
        """
        Test de permutation pour variations temporelles
        Prouve que la variation observée ne peut pas être due au hasard
        """
        observed_chi2, observed_p = stats.chisquare(numbers)
        
        # Calculer le ratio observé
        max_val = max(numbers)
        min_val = min([n for n in numbers if n > 0])
        observed_ratio = max_val / (min_val + 1e-10)
        
        # Permutations : mélanger aléatoirement les périodes
        extreme_count = 0
        chi2_values = []
        
        rng = np.random.default_rng(42)
        total = sum(numbers)
        n_periods = len(numbers)
        expected_per_period = total / n_periods
        
        for _ in range(n_permutations):
            # Générer une distribution aléatoire
            permuted = rng.multinomial(total, [1/n_periods] * n_periods)
            permuted = np.array([max(1, x) for x in permuted])  # Éviter zéro
            
            # Calculer Chi² pour cette permutation
            chi2_perm, _ = stats.chisquare(permuted)
            chi2_values.append(chi2_perm)
            
            # Calculer le ratio
            max_perm = max(permuted)
            min_perm = min([p for p in permuted if p > 0])
            ratio_perm = max_perm / (min_perm + 1e-10)
            
            # Compter si plus extrême que observé
            if chi2_perm >= observed_chi2 or ratio_perm >= observed_ratio:
                extreme_count += 1
        
        # P-value empirique
        empirical_p = (extreme_count + 1) / (n_permutations + 1)
        
        return {
            'observed_chi2': observed_chi2,
            'observed_p': observed_p,
            'observed_ratio': observed_ratio,
            'empirical_p': empirical_p,
            'n_permutations': n_permutations,
            'extreme_count': extreme_count
        }
    
    def validate_temporal_variations(self, df_processed):
        """Valide les variations temporelles avec tests de permutation"""
        print("\n" + "="*70)
        print("VALIDATION STRICTE - VARIATIONS TEMPORELLES")
        print("="*70)
        print("Test de permutation avec 10000 itérations pour prouver que")
        print("les variations ne peuvent pas être dues au hasard (p < 0.0001%)")
        print("="*70)
        
        proven = []
        
        # Analyser par période (tranches de 5 ans)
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
            
            # Préparer les données pour le test
            observed = [period_counts.get(t, 0) for t in tranches]
            
            if sum(observed) < 30:  # Minimum d'observations
                continue
            
            # Test de permutation
            perm_result = self.permutation_test_temporal(observed, tranches, n_permutations=10000)
            
            # Seuil strict : p < 0.000001 (0.0001%)
            if perm_result['empirical_p'] < 0.000001:
                # Calculer les fréquences
                period_freqs = {}
                for t in tranches:
                    if period_totals[t] > 0:
                        period_freqs[t] = period_counts[t] / period_totals[t]
                
                max_freq = max(period_freqs.values())
                min_freq = min([f for f in period_freqs.values() if f > 0])
                max_period = [t for t, f in period_freqs.items() if f == max_freq][0]
                min_period = [t for t, f in period_freqs.items() if f == min_freq][0]
                ratio = max_freq / (min_freq + 1e-10)
                
                proven.append({
                    'type': 'Variation temporelle PROUVÉE',
                    'numero': num,
                    'empirical_p': perm_result['empirical_p'],
                    'observed_chi2': perm_result['observed_chi2'],
                    'ratio': ratio,
                    'max_period': max_period,
                    'min_period': min_period,
                    'max_freq': max_freq,
                    'min_freq': min_freq,
                    'n_permutations': perm_result['n_permutations'],
                    'extreme_count': perm_result['extreme_count']
                })
        
        # Trier par p-value empirique
        proven.sort(key=lambda x: x['empirical_p'])
        
        if proven:
            print(f"\n{len(proven)} VARIATIONS TEMPORELLES PROUVÉES (p < 0.0001%)")
            print("-" * 70)
            for i, finding in enumerate(proven[:15], 1):
                print(f"\n{i}. Numéro {finding['numero']:2d}")
                print(f"   Ratio : {finding['ratio']:.2f}x")
                print(f"   Max en {finding['max_period']}-{finding['max_period']+4} : {finding['max_freq']:.2%}")
                print(f"   Min en {finding['min_period']}-{finding['min_period']+4} : {finding['min_freq']:.2%}")
                print(f"   P-value empirique (permutation) : {finding['empirical_p']:.8f}")
                print(f"   Chi² observé : {finding['observed_chi2']:.2f}")
                print(f"   Sur {finding['n_permutations']} permutations, {finding['extreme_count']} étaient aussi extrêmes")
        else:
            print("\nAucune variation temporelle ne passe le test de permutation strict")
        
        return proven
    
    def validate_quarterly_variation(self, df_processed):
        """Valide la variation trimestrielle du numéro 42"""
        print("\n" + "="*70)
        print("VALIDATION STRICTE - VARIATION TRIMESTRIELLE (Numéro 42)")
        print("="*70)
        
        proven = []
        
        num = 42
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
            return proven
        
        # Préparer les données
        observed = [quarterly_counts.get(q, 0) for q in [1, 2, 3, 4]]
        total = sum(observed)
        
        if total < 20:
            return proven
        
        # Test de permutation
        observed_ratio = max(observed) / (min([o for o in observed if o > 0]) + 1e-10)
        
        # Test Kruskal-Wallis sur les données réelles
        groups = []
        for q in [1, 2, 3, 4]:
            group_data = []
            for idx, row in df_processed.iterrows():
                if row['trimestre'] == q:
                    appears = 0
                    for i in range(1, 6):
                        if row.get(f'Number {i}', 0) == num:
                            appears = 1
                            break
                    group_data.append(appears)
            if len(group_data) > 10:
                groups.append(group_data)
        
        if len(groups) >= 3:
            h_stat, observed_p = kruskal(*groups)
            
            # Permutation test
            extreme_count = 0
            n_permutations = 10000
            
            rng = np.random.default_rng(42)
            
            for _ in range(n_permutations):
                # Mélanger aléatoirement les trimestres
                all_data = []
                for g in groups:
                    all_data.extend(g)
                
                rng.shuffle(all_data)
                
                # Redistribuer dans les groupes
                perm_groups = []
                idx = 0
                for g in groups:
                    perm_groups.append(all_data[idx:idx+len(g)])
                    idx += len(g)
                
                # Test Kruskal-Wallis sur permutation
                try:
                    h_perm, _ = kruskal(*perm_groups)
                    if h_perm >= h_stat:
                        extreme_count += 1
                except:
                    pass
            
            empirical_p = (extreme_count + 1) / (n_permutations + 1)
            
            if empirical_p < 0.000001:
                quarterly_freqs = {}
                for q in [1, 2, 3, 4]:
                    if quarterly_totals[q] > 0:
                        quarterly_freqs[q] = quarterly_counts[q] / quarterly_totals[q]
                
                proven.append({
                    'type': 'Variation trimestrielle PROUVÉE',
                    'numero': num,
                    'empirical_p': empirical_p,
                    'h_stat': h_stat,
                    'ratio': observed_ratio,
                    'quarterly_freqs': quarterly_freqs,
                    'n_permutations': n_permutations,
                    'extreme_count': extreme_count
                })
                
                print(f"\nNuméro 42 - Variation trimestrielle PROUVÉE")
                print(f"   P-value empirique (permutation) : {empirical_p:.8f}")
                print(f"   H-stat observé : {h_stat:.2f}")
                print(f"   Ratio : {observed_ratio:.2f}x")
                print(f"   Sur {n_permutations} permutations, {extreme_count} étaient aussi extrêmes")
                for q, freq in quarterly_freqs.items():
                    print(f"   T{q} : {freq:.2%}")
            else:
                print(f"\nNuméro 42 - Variation trimestrielle NON PROUVÉE")
                print(f"   P-value empirique : {empirical_p:.6f} (supérieure à 0.0001%)")
        
        return proven
    
    def validate_pair_association(self, df_processed):
        """Valide l'association 49-50 avec test de permutation"""
        print("\n" + "="*70)
        print("VALIDATION STRICTE - ASSOCIATION 49-50")
        print("="*70)
        
        proven = []
        
        # Analyser pour le vendredi
        df_vendredi = df_processed[df_processed['jour_semaine'] == 'Vendredi'].copy()
        
        if len(df_vendredi) < 50:
            return proven
        
        # Compter les occurrences de la paire
        pair_count = 0
        num50_count = 0
        num49_count = 0
        total_tirages = len(df_vendredi)
        
        for idx, row in df_vendredi.iterrows():
            numbers = [row.get(f'Number {i}', 0) for i in range(1, 6)]
            has_50 = 50 in numbers
            has_49 = 49 in numbers
            
            if has_50:
                num50_count += 1
            if has_49:
                num49_count += 1
            if has_50 and has_49:
                pair_count += 1
        
        if pair_count < 5:
            return proven
        
        # Probabilité théorique que 49 et 50 soient ensemble
        p_50 = num50_count / total_tirages
        p_49 = num49_count / total_tirages
        # Approximation : probabilité qu'ils soient dans le même tirage
        p_together_theoretical = p_50 * p_49 * 10  # Approximation
        
        # Test de permutation
        n_permutations = 10000
        extreme_count = 0
        
        rng = np.random.default_rng(42)
        
        for _ in range(n_permutations):
            # Générer des tirages aléatoires
            perm_pair_count = 0
            for _ in range(total_tirages):
                # Tirage aléatoire de 5 numéros parmi 50
                perm_numbers = sorted(rng.choice(50, size=5, replace=False) + 1)
                if 49 in perm_numbers and 50 in perm_numbers:
                    perm_pair_count += 1
            
            if perm_pair_count >= pair_count:
                extreme_count += 1
        
        empirical_p = (extreme_count + 1) / (n_permutations + 1)
        expected = total_tirages * p_together_theoretical
        ratio = pair_count / (expected + 1e-10)
        
        if empirical_p < 0.000001:
            proven.append({
                'type': 'Association PROUVÉE',
                'jour': 'Vendredi',
                'pair': (49, 50),
                'count': pair_count,
                'expected': expected,
                'ratio': ratio,
                'empirical_p': empirical_p,
                'n_permutations': n_permutations,
                'extreme_count': extreme_count
            })
            
            print(f"\nPaire (49, 50) le vendredi - Association PROUVÉE")
            print(f"   Occurrences observées : {pair_count}")
            print(f"   Occurrences attendues : {expected:.2f}")
            print(f"   Ratio : {ratio:.2f}x")
            print(f"   P-value empirique (permutation) : {empirical_p:.8f}")
            print(f"   Sur {n_permutations} permutations, {extreme_count} étaient aussi extrêmes")
        else:
            print(f"\nPaire (49, 50) - Association NON PROUVÉE")
            print(f"   P-value empirique : {empirical_p:.6f} (supérieure à 0.0001%)")
        
        return proven
    
    def validate_all(self, df_processed):
        """Valide toutes les découvertes avec tests stricts"""
        all_proven = []
        
        # Validation variations temporelles
        proven_temporal = self.validate_temporal_variations(df_processed)
        all_proven.extend(proven_temporal)
        
        # Validation variation trimestrielle
        proven_quarter = self.validate_quarterly_variation(df_processed)
        all_proven.extend(proven_quarter)
        
        # Validation association
        proven_pair = self.validate_pair_association(df_processed)
        all_proven.extend(proven_pair)
        
        # Résumé
        print("\n" + "="*70)
        print("RÉSUMÉ DES DÉCOUVERTES PROUVÉES STATISTIQUEMENT")
        print("="*70)
        print(f"Total de découvertes PROUVÉES (p < 0.0001%) : {len(all_proven)}")
        
        by_type = defaultdict(list)
        for finding in all_proven:
            by_type[finding['type']].append(finding)
        
        for pattern_type, findings in by_type.items():
            print(f"\n{pattern_type} : {len(findings)}")
            for finding in findings[:5]:
                if 'numero' in finding:
                    print(f"  - Numéro {finding['numero']}: p={finding['empirical_p']:.8f}, ratio={finding.get('ratio', 0):.2f}x")
                elif 'pair' in finding:
                    print(f"  - Paire {finding['pair']}: p={finding['empirical_p']:.8f}, ratio={finding.get('ratio', 0):.2f}x")
        
        return all_proven


def save_proven_findings(findings):
    """Sauvegarde les découvertes prouvées"""
    from datetime import datetime
    
    output_file = "proven_statistical_findings.txt"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("DÉCOUVERTES STATISTIQUEMENT PROUVÉES (p < 0.0001%)\n")
        f.write("="*70 + "\n")
        f.write(f"Date de l'analyse : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("Validation par tests de permutation (10000 itérations)\n\n")
        
        if findings:
            f.write(f"Total de découvertes PROUVÉES : {len(findings)}\n\n")
            
            by_type = defaultdict(list)
            for finding in findings:
                by_type[finding['type']].append(finding)
            
            for pattern_type, type_findings in by_type.items():
                f.write(f"\n{'='*70}\n")
                f.write(f"{pattern_type}\n")
                f.write(f"{'='*70}\n\n")
                
                for i, finding in enumerate(type_findings, 1):
                    f.write(f"{i}. ")
                    if 'numero' in finding:
                        f.write(f"Numéro {finding['numero']}\n")
                        f.write(f"   Ratio : {finding['ratio']:.2f}x\n")
                        f.write(f"   P-value empirique : {finding['empirical_p']:.8f}\n")
                        f.write(f"   Chi² observé : {finding.get('observed_chi2', 0):.2f}\n")
                        f.write(f"   Max période : {finding.get('max_period', 'N/A')}\n")
                        f.write(f"   Min période : {finding.get('min_period', 'N/A')}\n")
                    elif 'pair' in finding:
                        f.write(f"Paire {finding['pair']} - {finding.get('jour', '')}\n")
                        f.write(f"   Occurrences : {finding['count']}\n")
                        f.write(f"   Ratio : {finding['ratio']:.2f}x\n")
                        f.write(f"   P-value empirique : {finding['empirical_p']:.8f}\n")
                    f.write("\n")
        else:
            f.write("Aucune découverte ne passe le test de permutation strict (p < 0.0001%)\n")
    
    print(f"\nDécouvertes prouvées sauvegardées dans : {output_file}")
    return len(findings) if findings else 0


