"""
Recherche exhaustive de patterns incroyables
Analyse tous les angles possibles pour trouver des anomalies statistiques extrêmes
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import chi2_contingency, fisher_exact, binomtest
from statsmodels.stats.multitest import multipletests
from collections import Counter, defaultdict
from itertools import combinations
import warnings
warnings.filterwarnings('ignore')


def permutation_pvalue_pair(pair, draws_count, observed_count, n_perms=500):
    """P-value empirique par permutation pour une paire de numéros.

    On simule des tirages uniformes (5 numéros sans remise sur 50),
    on compte le nombre de tirages où la paire apparaît, puis on
    calcule la proportion de simulations où ce compte dépasse l'observé.
    """
    rng = np.random.default_rng(seed=42)
    exceed = 0
    for _ in range(n_perms):
        present = 0
        for _ in range(draws_count):
            draw = rng.choice(50, size=5, replace=False) + 1  # 1..50 sans remise
            if (pair[0] in draw) and (pair[1] in draw):
                present += 1
        if present >= observed_count:
            exceed += 1
    return (exceed + 1) / (n_perms + 1)


class IncrediblePatternsSearch:
    """Recherche exhaustive de patterns incroyables"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.incredible_findings = []
    
    def prepare_data(self, df):
        """Prépare les données"""
        df = df.copy()
        df['date_parsed'] = pd.to_datetime(df['Date'])
        df['jour_semaine'] = df['date_parsed'].dt.day_name()
        df['jour_semaine'] = df['jour_semaine'].map({'Tuesday': 'Mardi', 'Friday': 'Vendredi'})
        df['mois'] = df['date_parsed'].dt.month
        df['annee'] = df['date_parsed'].dt.year
        df['jour_mois'] = df['date_parsed'].dt.day
        df['semaine_annee'] = df['date_parsed'].dt.isocalendar().week
        return df
    
    def find_incredible_sequences(self, df_processed):
        """Cherche des séquences de numéros consécutifs incroyables"""
        print("\n" + "="*70)
        print("Recherche de séquences consécutives incroyables")
        print("="*70)
        
        incredible = []
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) < 50:
                continue
            
            # Chercher des séquences consécutives dans les tirages
            sequences_found = defaultdict(int)
            
            for idx, row in df_jour.iterrows():
                numbers = sorted([row.get(f'Number {i}', 0) for i in range(1, 6)])
                # Chercher des séquences de 3, 4, 5 numéros consécutifs
                for i in range(len(numbers) - 2):
                    if numbers[i+1] == numbers[i] + 1 and numbers[i+2] == numbers[i] + 2:
                        seq = tuple(numbers[i:i+3])
                        sequences_found[seq] += 1
                    if i < len(numbers) - 3:
                        if numbers[i+3] == numbers[i] + 3:
                            seq = tuple(numbers[i:i+4])
                            sequences_found[seq] += 1
            
            # Test statistique : probabilité d'avoir une séquence de 3 consécutifs
            # Probabilité théorique très faible
            total_tirages = len(df_jour)
            for seq, count in sequences_found.items():
                if len(seq) >= 3 and count > 5:
                    # Probabilité d'avoir 3 consécutifs dans 5 numéros parmi 50
                    # Approximation : très faible, environ 0.01%
                    expected = total_tirages * 0.0001
                    if count > expected * 3:  # 3 fois plus que prévu
                        result = binomtest(count, total_tirages, 0.0001, alternative='greater')
                        p_value = result.pvalue
                        if p_value < 0.001:
                            incredible.append({
                                'type': 'Séquence consécutive',
                                'jour': jour,
                                'sequence': seq,
                                'count': count,
                                'expected': expected,
                                'ratio': count / (expected + 1e-10),
                                'p_value': p_value
                            })
        
        if incredible:
            print(f"\n{len(incredible)} séquences incroyables trouvées !")
            for finding in incredible[:10]:
                print(f"  {finding['jour']}: Séquence {finding['sequence']} - {finding['count']} fois "
                      f"(ratio: {finding['ratio']:.1f}x, p={finding['p_value']:.6f})")
        else:
            print("\nAucune séquence consécutive incroyable trouvée")
        
        return incredible
    
    def find_incredible_combinations(self, df_processed):
        """Cherche des combinaisons de numéros qui apparaissent ensemble de manière incroyable"""
        print("\n" + "="*70)
        print("Recherche de combinaisons incroyables")
        print("="*70)
        
        incredible = []
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) < 100:
                continue
            
            # Chercher des paires de numéros qui apparaissent ensemble
            pairs_count = defaultdict(int)
            num1_count = defaultdict(int)
            num2_count = defaultdict(int)
            
            for idx, row in df_jour.iterrows():
                numbers = [row.get(f'Number {i}', 0) for i in range(1, 6)]
                for num1, num2 in combinations(numbers, 2):
                    if num1 != num2:
                        pairs_count[(min(num1, num2), max(num1, num2))] += 1
                        num1_count[num1] += 1
                        num2_count[num2] += 1
            
            total_tirages = len(df_jour)
            
            # Test statistique pour chaque paire
            for (n1, n2), pair_count in pairs_count.items():
                if pair_count < 10:
                    continue
                
                # Probabilité théorique que deux numéros apparaissent ensemble
                # P(n1 et n2) = P(n1) * P(n2) * (nombre de façons de choisir 2 parmi 5)
                p1 = num1_count[n1] / (total_tirages * 5)
                p2 = num2_count[n2] / (total_tirages * 5)
                # Approximation : probabilité qu'ils soient dans le même tirage
                p_together = p1 * p2 * 10  # Approximation
                expected = total_tirages * p_together
                
                if expected > 0 and pair_count > expected * 2.5:
                    result = binomtest(pair_count, total_tirages, p_together, alternative='greater')
                    p_value = result.pvalue
                    if p_value < 0.0001:
                        incredible.append({
                            'type': 'Combinaison incroyable',
                            'jour': jour,
                            'pair': (n1, n2),
                            'count': pair_count,
                            'expected': expected,
                            'ratio': pair_count / expected,
                            'p_value': p_value,
                            'draws_count': total_tirages
                        })
        
        if incredible:
            incredible.sort(key=lambda x: (x['p_value'], -x['ratio']))
            print(f"\n{len(incredible)} combinaisons incroyables trouvées !")
            for finding in incredible[:10]:
                print(f"  {finding['jour']}: Paire {finding['pair']} - {finding['count']} fois "
                      f"(ratio: {finding['ratio']:.2f}x, p={finding['p_value']:.6f})")
        else:
            print("\nAucune combinaison incroyable trouvée")
        
        return incredible
    
    def find_incredible_gaps(self, df_processed):
        """Cherche des écarts (gaps) incroyables entre numéros"""
        print("\n" + "="*70)
        print("Recherche d'écarts incroyables entre numéros")
        print("="*70)
        
        incredible = []
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) < 50:
                continue
            
            gap_patterns = defaultdict(int)
            
            for idx, row in df_jour.iterrows():
                numbers = sorted([row.get(f'Number {i}', 0) for i in range(1, 6)])
                gaps = [numbers[i+1] - numbers[i] for i in range(len(numbers)-1)]
                
                # Chercher des patterns de gaps spécifiques
                gap_tuple = tuple(gaps)
                gap_patterns[gap_tuple] += 1
            
            total_tirages = len(df_jour)
            
            # Probabilité d'un pattern de gaps spécifique est très faible
            for gap_pattern, count in gap_patterns.items():
                if count > 5:
                    # Probabilité très faible d'avoir exactement ce pattern
                    expected = total_tirages * 0.00001  # Approximation très conservatrice
                    if count > expected * 5:
                        result = binomtest(count, total_tirages, 0.00001, alternative='greater')
                        p_value = result.pvalue
                        if p_value < 0.001:
                            incredible.append({
                                'type': 'Pattern de gaps',
                                'jour': jour,
                                'gaps': gap_pattern,
                                'count': count,
                                'ratio': count / (expected + 1e-10),
                                'p_value': p_value
                            })
        
        if incredible:
            print(f"\n{len(incredible)} patterns de gaps incroyables trouvés !")
            for finding in incredible[:5]:
                print(f"  {finding['jour']}: Gaps {finding['gaps']} - {finding['count']} fois "
                      f"(ratio: {finding['ratio']:.1f}x, p={finding['p_value']:.6f})")
        else:
            print("\nAucun pattern de gaps incroyable trouvé")
        
        return incredible
    
    def find_incredible_sum_patterns(self, df_processed):
        """Cherche des patterns incroyables dans la somme des numéros"""
        print("\n" + "="*70)
        print("Recherche de patterns incroyables dans les sommes")
        print("="*70)
        
        incredible = []
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) < 50:
                continue
            
            sums = []
            for idx, row in df_jour.iterrows():
                numbers = [row.get(f'Number {i}', 0) for i in range(1, 6)]
                sums.append(sum(numbers))
            
            sums = np.array(sums)
            mean_sum = np.mean(sums)
            std_sum = np.std(sums)
            
            # Chercher des sommes extrêmes qui apparaissent trop souvent
            # Somme théorique moyenne : 5 * 25.5 = 127.5
            theoretical_mean = 127.5
            theoretical_std = np.sqrt(5) * np.sqrt((50**2 - 1) / 12)  # Approximation
            
            # Chercher des écarts extrêmes
            z_scores = np.abs((sums - theoretical_mean) / theoretical_std)
            extreme_indices = np.where(z_scores > 3)[0]  # Plus de 3 écarts-types
            
            if len(extreme_indices) > len(sums) * 0.05:  # Plus de 5% de valeurs extrêmes
                p_value = stats.normaltest(sums)[1]
                if p_value < 0.0001:
                    incredible.append({
                        'type': 'Distribution des sommes',
                        'jour': jour,
                        'mean': mean_sum,
                        'std': std_sum,
                        'theoretical_mean': theoretical_mean,
                        'extreme_count': len(extreme_indices),
                        'extreme_percentage': len(extreme_indices) / len(sums) * 100,
                        'p_value': p_value
                    })
        
        if incredible:
            print(f"\n{len(incredible)} patterns de sommes incroyables trouvés !")
            for finding in incredible:
                print(f"  {finding['jour']}: Moyenne={finding['mean']:.1f} (théorique={finding['theoretical_mean']:.1f}), "
                      f"{finding['extreme_percentage']:.1f}% de valeurs extrêmes, p={finding['p_value']:.6f}")
        else:
            print("\nAucun pattern de sommes incroyable trouvé")
        
        return incredible
    
    def find_incredible_parity_patterns(self, df_processed):
        """Cherche des patterns incroyables dans la parité (pair/impair)"""
        print("\n" + "="*70)
        print("Recherche de patterns incroyables dans la parité")
        print("="*70)
        
        incredible = []
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) < 50:
                continue
            
            parity_patterns = defaultdict(int)
            
            for idx, row in df_jour.iterrows():
                numbers = [row.get(f'Number {i}', 0) for i in range(1, 6)]
                parity = tuple([n % 2 for n in numbers])  # 0=pair, 1=impair
                parity_patterns[parity] += 1
            
            total_tirages = len(df_jour)
            
            # Probabilité théorique d'un pattern de parité spécifique : 1/32 = 0.03125
            for pattern, count in parity_patterns.items():
                expected = total_tirages * 0.03125
                if count > expected * 2.5:  # 2.5 fois plus que prévu
                    result = binomtest(count, total_tirages, 0.03125, alternative='greater')
                    p_value = result.pvalue
                    if p_value < 0.0001:
                        pair_count = pattern.count(0)
                        impair_count = pattern.count(1)
                        incredible.append({
                            'type': 'Pattern de parité',
                            'jour': jour,
                            'pattern': pattern,
                            'pairs': pair_count,
                            'impairs': impair_count,
                            'count': count,
                            'expected': expected,
                            'ratio': count / expected,
                            'p_value': p_value
                        })
        
        if incredible:
            incredible.sort(key=lambda x: (x['p_value'], -x['ratio']))
            print(f"\n{len(incredible)} patterns de parité incroyables trouvés !")
            for finding in incredible[:5]:
                print(f"  {finding['jour']}: {finding['pairs']} pairs, {finding['impairs']} impairs - "
                      f"{finding['count']} fois (ratio: {finding['ratio']:.2f}x, p={finding['p_value']:.6f})")
        else:
            print("\nAucun pattern de parité incroyable trouvé")
        
        return incredible
    
    def find_incredible_range_patterns(self, df_processed):
        """Cherche des patterns incroyables dans l'étendue (différence max-min)"""
        print("\n" + "="*70)
        print("Recherche de patterns incroyables dans l'étendue")
        print("="*70)
        
        incredible = []
        
        for jour in ['Mardi', 'Vendredi']:
            df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            
            if len(df_jour) < 50:
                continue
            
            ranges = []
            for idx, row in df_jour.iterrows():
                numbers = [row.get(f'Number {i}', 0) for i in range(1, 6)]
                if numbers:
                    ranges.append(max(numbers) - min(numbers))
            
            ranges = np.array(ranges)
            
            # Étendue théorique moyenne : environ 35-40
            # Chercher des étendues extrêmes qui apparaissent trop souvent
            range_counts = Counter(ranges)
            
            for range_val, count in range_counts.items():
                if count > 20:
                    # Probabilité d'une étendue spécifique : très variable, approximation
                    expected = len(ranges) * 0.02  # Approximation conservatrice
                    if count > expected * 3:
                        result = binomtest(count, len(ranges), 0.02, alternative='greater')
                        p_value = result.pvalue
                        if p_value < 0.0001:
                            incredible.append({
                                'type': 'Pattern d\'étendue',
                                'jour': jour,
                                'range': range_val,
                                'count': count,
                                'expected': expected,
                                'ratio': count / expected,
                                'p_value': p_value
                            })
        
        if incredible:
            print(f"\n{len(incredible)} patterns d'étendue incroyables trouvés !")
            for finding in incredible[:5]:
                print(f"  {finding['jour']}: Étendue {finding['range']} - {finding['count']} fois "
                      f"(ratio: {finding['ratio']:.1f}x, p={finding['p_value']:.6f})")
        else:
            print("\nAucun pattern d'étendue incroyable trouvé")
        
        return incredible
    
    def find_incredible_day_of_month(self, df_processed):
        """Cherche des patterns incroyables selon le jour du mois"""
        print("\n" + "="*70)
        print("Recherche de patterns incroyables selon le jour du mois")
        print("="*70)
        
        incredible = []
        
        for num in range(1, 51):
            day_counts = defaultdict(int)
            day_totals = defaultdict(int)
            
            for idx, row in df_processed.iterrows():
                jour_mois = row['jour_mois']
                day_totals[jour_mois] += 1
                
                for i in range(1, 6):
                    if row.get(f'Number {i}', 0) == num:
                        day_counts[jour_mois] += 1
                        break
            
            if len(day_counts) < 10:
                continue
            
            # Test Chi²
            observed = [day_counts.get(d, 0) for d in range(1, 32)]
            expected = [sum(observed) / 31] * 31
            expected = [max(1, e) for e in expected]
            
            if sum(observed) > 30:
                chi2, p_value = stats.chisquare(observed, f_exp=expected)
                
                # Trouver les jours avec les plus grandes différences
                day_freqs = {}
                for d in range(1, 32):
                    if day_totals[d] > 0:
                        day_freqs[d] = day_counts.get(d, 0) / day_totals[d]
                
                if day_freqs:
                    max_freq = max(day_freqs.values())
                    min_freq = min([f for f in day_freqs.values() if f > 0])
                    max_day = [d for d, f in day_freqs.items() if f == max_freq][0]
                    min_day = [d for d, f in day_freqs.items() if f == min_freq][0]
                    ratio = max_freq / (min_freq + 1e-10)
                    
                    if p_value < 0.001 and ratio > 3.0:
                        incredible.append({
                            'type': 'Jour du mois',
                            'numero': num,
                            'p_value': p_value,
                            'chi2': chi2,
                            'max_day': max_day,
                            'min_day': min_day,
                            'ratio': ratio
                        })
        
        if incredible:
            incredible.sort(key=lambda x: (x['p_value'], -x['ratio']))
            print(f"\n{len(incredible)} patterns incroyables selon le jour du mois trouvés !")
            for finding in incredible[:10]:
                print(f"  Numéro {finding['numero']:2d}: Max jour {finding['max_day']}, Min jour {finding['min_day']}, "
                      f"ratio {finding['ratio']:.2f}x, p={finding['p_value']:.6f}")
        else:
            print("\nAucun pattern incroyable selon le jour du mois trouvé")
        
        return incredible
    
    def find_incredible_week_patterns(self, df_processed):
        """Cherche des patterns incroyables selon la semaine de l'année"""
        print("\n" + "="*70)
        print("Recherche de patterns incroyables selon la semaine de l'année")
        print("="*70)
        
        incredible = []
        
        # Grouper par tranches de 4 semaines
        for num in range(1, 51):
            week_groups = defaultdict(lambda: {'count': 0, 'total': 0})
            
            for idx, row in df_processed.iterrows():
                semaine = row['semaine_annee']
                group = (semaine - 1) // 4
                week_groups[group]['total'] += 1
                
                for i in range(1, 6):
                    if row.get(f'Number {i}', 0) == num:
                        week_groups[group]['count'] += 1
                        break
            
            if len(week_groups) < 5:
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
            
            if len(groups) >= 5:
                try:
                    h_stat, p_value = stats.kruskal(*groups)
                    
                    week_freqs = {}
                    for g, data in week_groups.items():
                        if data['total'] > 0:
                            week_freqs[g] = data['count'] / data['total']
                    
                    if week_freqs:
                        max_freq = max(week_freqs.values())
                        min_freq = min([f for f in week_freqs.values() if f > 0])
                        ratio = max_freq / (min_freq + 1e-10)
                        
                        if p_value < 0.0001 and ratio > 4.0:
                            incredible.append({
                                'type': 'Semaine de l\'année',
                                'numero': num,
                                'p_value': p_value,
                                'h_stat': h_stat,
                                'ratio': ratio
                            })
                except:
                    pass
        
        if incredible:
            incredible.sort(key=lambda x: (x['p_value'], -x['ratio']))
            print(f"\n{len(incredible)} patterns incroyables selon la semaine trouvés !")
            for finding in incredible[:10]:
                print(f"  Numéro {finding['numero']:2d}: ratio {finding['ratio']:.2f}x, "
                      f"H-stat={finding['h_stat']:.2f}, p={finding['p_value']:.6f}")
        else:
            print("\nAucun pattern incroyable selon la semaine trouvé")
        
        return incredible
    
    def verify_incredible_findings(self, all_findings):
        """Vérifie et valide les découvertes incroyables avec FDR et permutation."""
        print("\n" + "="*70)
        print("Vérification et validation des découvertes incroyables")
        print("="*70)
        
        if not all_findings:
            print("\nAucune découverte à vérifier")
            return []
        
        # FDR (Benjamini-Hochberg) sur toutes les p-values
        p_values = [f.get('p_value', 1.0) for f in all_findings]
        reject, qvals, _, _ = multipletests(p_values, alpha=0.001, method="fdr_bh")
        for f, q in zip(all_findings, qvals):
            f['q_value'] = q
        
        verified = []
        
        for finding, keep in zip(all_findings, reject):
            if not keep:
                continue
            
            # Critères stricts
            ratio = finding.get('ratio', 0)
            ftype = finding.get('type')
            passes = False
            
            # Seuils par type
            if ftype == 'Combinaison incroyable':
                if ratio > 3.0:
                    passes = True
            elif ftype in ['Séquence consécutive', 'Pattern de gaps', 'Pattern de parité',
                           'Pattern d\'étendue', 'Jour du mois', 'Semaine de l\'année',
                           'Distribution des sommes']:
                if ratio > 3.0 or finding.get('count', 0) > 10:
                    passes = True
            else:
                if ratio > 3.0:
                    passes = True
            
            if not passes:
                continue
            
            # Validation par permutation pour les paires
            if ftype == 'Combinaison incroyable':
                jour = finding.get('jour')
                pair = finding.get('pair')
                count = finding.get('count', 0)
                if jour and pair:
                    # Nombre de tirages pour ce jour
                    # Hypothèse : même nombre que total_tirages utilisé (stocké dans finding)
                    draws_count = finding.get('draws_count', 0)
                    if draws_count > 0:
                        perm_p = permutation_pvalue_pair(pair, draws_count, count, n_perms=500)
                        finding['perm_p_value'] = perm_p
                        if perm_p >= 0.001:
                            continue  # rejeter si la permutation ne confirme pas
            verified.append(finding)
        
        print(f"\n{len(verified)} découvertes vérifiées comme vraiment incroyables (FDR+Permutation)")
        
        return verified
    
    def search_all_patterns(self, df_processed):
        """Lance toutes les recherches"""
        all_findings = []
        
        findings_sequences = self.find_incredible_sequences(df_processed)
        findings_combinations = self.find_incredible_combinations(df_processed)
        findings_gaps = self.find_incredible_gaps(df_processed)
        findings_sums = self.find_incredible_sum_patterns(df_processed)
        findings_parity = self.find_incredible_parity_patterns(df_processed)
        findings_range = self.find_incredible_range_patterns(df_processed)
        findings_day_month = self.find_incredible_day_of_month(df_processed)
        findings_week = self.find_incredible_week_patterns(df_processed)
        
        all_findings.extend(findings_sequences)
        all_findings.extend(findings_combinations)
        all_findings.extend(findings_gaps)
        all_findings.extend(findings_sums)
        all_findings.extend(findings_parity)
        all_findings.extend(findings_range)
        all_findings.extend(findings_day_month)
        all_findings.extend(findings_week)
        
        # Vérifier et valider
        verified = self.verify_incredible_findings(all_findings)
        
        return verified


def save_incredible_findings(findings):
    """Sauvegarde les découvertes incroyables"""
    from datetime import datetime
    
    output_file = "incredible_patterns_findings.txt"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("="*70 + "\n")
        f.write("DÉCOUVERTES INCROYABLES - RECHERCHE EXHAUSTIVE\n")
        f.write("="*70 + "\n")
        f.write(f"Date de l'analyse : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        if findings:
            f.write(f"Total de découvertes incroyables : {len(findings)}\n\n")
            
            by_type = defaultdict(list)
            for finding in findings:
                by_type[finding['type']].append(finding)
            
            for pattern_type, type_findings in by_type.items():
                f.write(f"\n{'='*70}\n")
                f.write(f"{pattern_type}\n")
                f.write(f"{'='*70}\n\n")
                
                for i, finding in enumerate(type_findings[:20], 1):
                    f.write(f"{i}. ")
                    if 'jour' in finding:
                        f.write(f"{finding['jour']} - ")
                    if 'numero' in finding:
                        f.write(f"Numéro {finding['numero']} - ")
                    if 'sequence' in finding:
                        f.write(f"Séquence {finding['sequence']} - ")
                    if 'pair' in finding:
                        f.write(f"Paire {finding['pair']} - ")
                    if 'count' in finding:
                        f.write(f"{finding['count']} fois - ")
                    if 'ratio' in finding:
                        f.write(f"Ratio {finding['ratio']:.2f}x - ")
                    if 'p_value' in finding:
                        f.write(f"p={finding['p_value']:.6f}")
                    f.write("\n")
        else:
            f.write("Aucune découverte incroyable trouvée après vérification statistique stricte.\n")
    
    print(f"\nDécouvertes incroyables sauvegardées dans : {output_file}")
    return len(findings) if findings else 0

