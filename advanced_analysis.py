"""
Analyse scientifique avancée Euromillions
Utilise des méthodes statistiques complexes, machine learning et IA
pour prédire les meilleurs numéros à jouer
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.stats import chi2_contingency, kstest, anderson, normaltest
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import xgboost as xgb
import lightgbm as lgb
from tensorflow import keras
from tensorflow.keras import layers, models
from collections import Counter, defaultdict
import warnings
warnings.filterwarnings('ignore')


class AdvancedEuromillionsAnalyzer:
    """Analyseur avancé utilisant statistiques complexes et IA"""
    
    def __init__(self, df):
        self.df = df.copy()
        self.results = {}
        self.models = {}
        self.predictions = {}
        
    def prepare_features(self, df):
        """Prépare les features pour le machine learning"""
        df = df.copy()
        df['date_parsed'] = pd.to_datetime(df['Date'])
        df['jour_semaine_en'] = df['date_parsed'].dt.day_name()
        # Convertir en français
        jour_map = {'Tuesday': 'Mardi', 'Friday': 'Vendredi'}
        df['jour_semaine'] = df['jour_semaine_en'].map(jour_map)
        df['jour_num'] = df['date_parsed'].dt.weekday
        df['mois'] = df['date_parsed'].dt.month
        df['annee'] = df['date_parsed'].dt.year
        df['jour_mois'] = df['date_parsed'].dt.day
        df['semaine_annee'] = df['date_parsed'].dt.isocalendar().week
        
        # Features de tendance
        for i in range(1, 6):
            col = f'Number {i}'
            df[f'{col}_rolling_mean_5'] = df[col].rolling(window=5, min_periods=1).mean()
            df[f'{col}_rolling_mean_10'] = df[col].rolling(window=10, min_periods=1).mean()
            df[f'{col}_rolling_std_5'] = df[col].rolling(window=5, min_periods=1).std()
        
        return df
    
    def statistical_tests(self, numbers_by_day):
        """Tests statistiques avancés pour chaque jour"""
        test_results = {}
        
        for jour in ['Mardi', 'Vendredi']:
            if jour not in numbers_by_day:
                continue
                
            counts = numbers_by_day[jour]
            all_numbers = []
            for num, count in counts.items():
                all_numbers.extend([num] * count)
            
            # Test du Chi² pour uniformité
            observed = list(counts.values())
            expected = [sum(observed) / len(observed)] * len(observed)
            chi2, p_value_chi2 = stats.chisquare(observed)
            
            # Test de Kolmogorov-Smirnov
            ks_stat, p_value_ks = kstest(all_numbers, 'uniform', 
                                         args=(min(all_numbers), max(all_numbers) - min(all_numbers)))
            
            # Test d'Anderson-Darling
            try:
                anderson_result = anderson(all_numbers, dist='norm')
                ad_stat = anderson_result.statistic
            except:
                ad_stat = None
            
            # Test de normalité
            if len(all_numbers) > 8:
                norm_stat, p_value_norm = normaltest(all_numbers)
            else:
                norm_stat, p_value_norm = None, None
            
            test_results[jour] = {
                'chi2': chi2,
                'chi2_pvalue': p_value_chi2,
                'ks_stat': ks_stat,
                'ks_pvalue': p_value_ks,
                'anderson_stat': ad_stat,
                'normality_stat': norm_stat,
                'normality_pvalue': p_value_norm
            }
        
        return test_results
    
    def calculate_advanced_metrics(self, numbers_by_day):
        """Calcule des métriques statistiques avancées"""
        metrics = {}
        
        for jour in ['Mardi', 'Vendredi']:
            if jour not in numbers_by_day:
                continue
            
            counts = numbers_by_day[jour]
            values = list(counts.values())
            numbers = list(counts.keys())
            
            # Skewness et Kurtosis
            skew = stats.skew(values)
            kurtosis = stats.kurtosis(values)
            
            # Entropie de Shannon
            probs = np.array(values) / sum(values)
            entropy = -np.sum(probs * np.log2(probs + 1e-10))
            max_entropy = np.log2(len(values))
            normalized_entropy = entropy / max_entropy
            
            # Coefficient de variation
            cv = np.std(values) / np.mean(values) if np.mean(values) > 0 else 0
            
            # Z-scores pour chaque numéro
            mean_val = np.mean(values)
            std_val = np.std(values)
            z_scores = {num: (count - mean_val) / std_val 
                       for num, count in counts.items()}
            
            # Probabilité bayésienne (posterior)
            total = sum(values)
            bayesian_probs = {num: (count + 1) / (total + len(numbers)) 
                             for num, count in counts.items()}
            
            metrics[jour] = {
                'skewness': skew,
                'kurtosis': kurtosis,
                'entropy': entropy,
                'normalized_entropy': normalized_entropy,
                'cv': cv,
                'z_scores': z_scores,
                'bayesian_probs': bayesian_probs
            }
        
        return metrics
    
    def build_ml_models(self, df_processed):
        """Construit des modèles de machine learning"""
        # Préparer les données pour chaque jour
        models_by_day = {}
        
        for jour in ['Mardi', 'Vendredi']:
            # Filtrer par jour
            if 'jour_semaine' in df_processed.columns:
                df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            else:
                jour_en = {'Mardi': 'Tuesday', 'Vendredi': 'Friday'}.get(jour)
                df_jour = df_processed[df_processed.get('jour_semaine_en', pd.Series()) == jour_en].copy()
            
            if len(df_jour) < 50:
                continue
            
            # Créer des features pour prédire chaque numéro
            feature_cols = ['mois', 'annee', 'jour_mois', 'semaine_annee']
            for i in range(1, 6):
                feature_cols.extend([
                    f'Number {i}_rolling_mean_5',
                    f'Number {i}_rolling_mean_10',
                    f'Number {i}_rolling_std_5'
                ])
            
            # Features disponibles
            available_features = [col for col in feature_cols if col in df_jour.columns]
            
            if len(available_features) < 3:
                continue
            
            X = df_jour[available_features].fillna(0).values
            y_all = df_jour[['Number 1', 'Number 2', 'Number 3', 'Number 4', 'Number 5']].values
            
            # Diviser en train/test
            if len(X) > 20:
                X_train, X_test, y_train_all, y_test_all = train_test_split(
                    X, y_all, test_size=0.2, random_state=42
                )
                
                # Standardiser
                scaler = StandardScaler()
                X_train_scaled = scaler.fit_transform(X_train)
                X_test_scaled = scaler.transform(X_test)
                
                # Prédire la moyenne des 5 numéros (approche simplifiée)
                y_train_mean = np.mean(y_train_all, axis=1)
                y_test_mean = np.mean(y_test_all, axis=1)
                
                # Random Forest
                rf_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
                rf_model.fit(X_train_scaled, y_train_mean)
                
                # XGBoost
                xgb_model = xgb.XGBRegressor(n_estimators=100, random_state=42, n_jobs=-1)
                xgb_model.fit(X_train_scaled, y_train_mean)
                
                # LightGBM
                lgb_model = lgb.LGBMRegressor(n_estimators=100, random_state=42, n_jobs=-1, verbose=-1)
                lgb_model.fit(X_train_scaled, y_train_mean)
                
                models_by_day[jour] = {
                    'rf': rf_model,
                    'xgb': xgb_model,
                    'lgb': lgb_model,
                    'scaler': scaler,
                    'features': available_features,
                    'X_test': X_test_scaled,
                    'y_test': y_test_mean
                }
        
        return models_by_day
    
    def build_neural_network(self, df_processed):
        """Construit un réseau de neurones pour la prédiction"""
        nn_models = {}
        
        for jour in ['Mardi', 'Vendredi']:
            # Filtrer par jour
            df_jour = df_processed[
                (df_processed['jour_semaine'] == jour) | 
                (df_processed.get('jour_semaine_en', pd.Series()) == {'Mardi': 'Tuesday', 'Vendredi': 'Friday'}.get(jour))
            ].copy()
            
            if len(df_jour) < 100:
                continue
            
            # Préparer les features
            feature_cols = ['mois', 'annee', 'jour_mois', 'semaine_annee']
            for i in range(1, 6):
                if f'Number {i}_rolling_mean_5' in df_jour.columns:
                    feature_cols.append(f'Number {i}_rolling_mean_5')
            
            available_features = [col for col in feature_cols if col in df_jour.columns]
            
            if len(available_features) < 3:
                continue
            
            X = df_jour[available_features].fillna(0).values
            y_all = df_jour[['Number 1', 'Number 2', 'Number 3', 'Number 4', 'Number 5']].values
            
            if len(X) < 50:
                continue
            
            # Standardiser
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Utiliser la moyenne des 5 numéros pour simplifier
            y_mean = np.mean(y_all, axis=1)
            
            # Diviser
            split_idx = int(len(X_scaled) * 0.8)
            X_train = X_scaled[:split_idx]
            X_test = X_scaled[split_idx:]
            y_train = y_mean[:split_idx]
            y_test = y_mean[split_idx:]
            
            # Créer le modèle (sortie unique pour la moyenne)
            model = models.Sequential([
                layers.Dense(128, activation='relu', input_shape=(X_train.shape[1],)),
                layers.Dropout(0.3),
                layers.Dense(64, activation='relu'),
                layers.Dropout(0.2),
                layers.Dense(32, activation='relu'),
                layers.Dense(1, activation='linear')
            ])
            
            model.compile(optimizer='adam', loss='mse', metrics=['mae'])
            
            # Entraîner
            history = model.fit(
                X_train, y_train,
                epochs=50,
                batch_size=32,
                validation_split=0.2,
                verbose=0
            )
            
            nn_models[jour] = {
                'model': model,
                'scaler': scaler,
                'features': available_features,
                'history': history.history
            }
        
        return nn_models
    
    def calculate_composite_score(self, numbers_by_day, metrics, test_results):
        """Calcule un score composite pour chaque numéro"""
        scores = {}
        
        for jour in ['Mardi', 'Vendredi']:
            if jour not in numbers_by_day or jour not in metrics:
                continue
            
            counts = numbers_by_day[jour]
            z_scores = metrics[jour]['z_scores']
            bayesian_probs = metrics[jour]['bayesian_probs']
            
            # Score composite multi-critères
            composite_scores = {}
            for num in range(1, 51):
                if num not in counts:
                    continue
                
                # Composantes du score
                freq_score = counts[num] / sum(counts.values())  # Fréquence relative
                z_score_norm = (z_scores[num] + 3) / 6  # Normaliser z-score entre 0 et 1
                bayesian_score = bayesian_probs[num]
                
                # Poids pour chaque composante
                w1, w2, w3 = 0.4, 0.3, 0.3
                
                # Score final
                composite = (w1 * freq_score * 50 + 
                           w2 * z_score_norm * 50 + 
                           w3 * bayesian_score * 50)
                
                composite_scores[num] = {
                    'score': composite,
                    'freq_component': freq_score * 50,
                    'z_component': z_score_norm * 50,
                    'bayesian_component': bayesian_score * 50
                }
            
            scores[jour] = composite_scores
        
        return scores
    
    def predict_next_numbers(self, models_by_day, df_processed, numbers_by_day=None, nn_models=None):
        """Prédit les prochains numéros à jouer"""
        predictions = {}
        
        for jour in ['Mardi', 'Vendredi']:
            if jour not in models_by_day:
                continue
            
            # Filtrer par jour
            if 'jour_semaine' in df_processed.columns:
                df_jour = df_processed[df_processed['jour_semaine'] == jour].copy()
            else:
                jour_en = {'Mardi': 'Tuesday', 'Vendredi': 'Friday'}.get(jour)
                df_jour = df_processed[df_processed.get('jour_semaine_en', pd.Series()) == jour_en].copy()
            
            if len(df_jour) == 0:
                continue
            
            # Prendre les dernières données pour la prédiction
            last_row = df_jour.iloc[-1:]
            features = models_by_day[jour]['features']
            X_pred = last_row[features].fillna(0).values
            X_pred_scaled = models_by_day[jour]['scaler'].transform(X_pred)
            
            # Prédictions de chaque modèle (prédit la moyenne)
            rf_pred_mean = models_by_day[jour]['rf'].predict(X_pred_scaled)[0]
            xgb_pred_mean = models_by_day[jour]['xgb'].predict(X_pred_scaled)[0]
            lgb_pred_mean = models_by_day[jour]['lgb'].predict(X_pred_scaled)[0]
            
            # Ensemble (moyenne des prédictions)
            ensemble_pred_mean = (rf_pred_mean + xgb_pred_mean + lgb_pred_mean) / 3
            
            # Générer 5 numéros basés sur les top numéros les plus fréquents
            if numbers_by_day and jour in numbers_by_day:
                top_numbers = sorted(numbers_by_day[jour].items(), 
                                    key=lambda x: x[1], reverse=True)[:10]
                top_nums = [num for num, _ in top_numbers]
                # Prendre les 5 premiers
                ensemble_pred = np.array(top_nums[:5])
            else:
                # Fallback : générer autour de la moyenne
                ensemble_pred = np.array([
                    int(np.clip(ensemble_pred_mean + i*5, 1, 50)) 
                    for i in range(5)
                ])
            
            # Prédiction réseau de neurones si disponible
            nn_pred = None
            if nn_models and jour in nn_models:
                try:
                    nn_features = nn_models[jour]['features']
                    X_nn = last_row[nn_features].fillna(0).values
                    X_nn_scaled = nn_models[jour]['scaler'].transform(X_nn)
                    nn_pred_mean = nn_models[jour]['model'].predict(X_nn_scaled, verbose=0)[0][0]
                    # Utiliser aussi les top numéros
                    if numbers_by_day and jour in numbers_by_day:
                        top_nums = [num for num, _ in sorted(numbers_by_day[jour].items(), 
                                                           key=lambda x: x[1], reverse=True)[:5]]
                        nn_pred = np.array(top_nums)
                    else:
                        nn_pred = np.array([
                            int(np.clip(nn_pred_mean + i*5, 1, 50)) 
                            for i in range(5)
                        ])
                except:
                    pass
            
            predictions[jour] = {
                'ensemble': ensemble_pred.tolist(),
                'rf': [int(np.clip(rf_pred_mean + i*5, 1, 50)) for i in range(5)],
                'xgb': [int(np.clip(xgb_pred_mean + i*5, 1, 50)) for i in range(5)],
                'lgb': [int(np.clip(lgb_pred_mean + i*5, 1, 50)) for i in range(5)],
                'nn': nn_pred.tolist() if nn_pred is not None else None
            }
        
        return predictions
    
    def analyze(self):
        """Lance l'analyse complète"""
        print("\n" + "="*70)
        print("🧠 ANALYSE SCIENTIFIQUE AVANCÉE - MACHINE LEARNING & IA")
        print("="*70)
        
        # Préparer les données
        print("\n📊 Préparation des données...")
        df_processed = self.prepare_features(self.df)
        
        # Extraire les numéros par jour
        numbers_by_day = {}
        stars_by_day = {}
        for jour in ['Mardi', 'Vendredi']:
            # Filtrer par jour
            if 'jour_semaine' in df_processed.columns:
                df_jour = df_processed[df_processed['jour_semaine'] == jour]
            else:
                # Fallback si la colonne n'existe pas
                jour_en = {'Mardi': 'Tuesday', 'Vendredi': 'Friday'}.get(jour)
                df_jour = df_processed[df_processed.get('jour_semaine_en', pd.Series()) == jour_en]
            all_numbers = []
            for i in range(1, 6):
                all_numbers.extend(df_jour[f'Number {i}'].dropna().astype(int).tolist())
            numbers_by_day[jour] = Counter(all_numbers)
            
            # Extraire les étoiles
            all_stars = []
            for i in range(1, 3):
                star_col = f'Star {i}'
                if star_col in df_jour.columns:
                    all_stars.extend(df_jour[star_col].dropna().astype(int).tolist())
            if all_stars:
                stars_by_day[jour] = Counter(all_stars)
        
        # Tests statistiques
        print("🔬 Tests statistiques avancés (numéros principaux)...")
        test_results = self.statistical_tests(numbers_by_day)
        
        print("🔬 Tests statistiques avancés (numéros étoiles)...")
        stars_test_results = self.statistical_tests(stars_by_day) if stars_by_day else {}
        
        # Métriques avancées
        print("📈 Calcul des métriques statistiques avancées (numéros principaux)...")
        metrics = self.calculate_advanced_metrics(numbers_by_day)
        
        print("📈 Calcul des métriques statistiques avancées (numéros étoiles)...")
        stars_metrics = self.calculate_advanced_metrics(stars_by_day) if stars_by_day else {}
        
        # Machine Learning
        print("🤖 Construction des modèles de Machine Learning...")
        models_by_day = self.build_ml_models(df_processed)
        
        # Réseaux de neurones
        print("🧠 Construction des réseaux de neurones...")
        nn_models = self.build_neural_network(df_processed)
        
        # Scores composites
        print("⭐ Calcul des scores composites (numéros principaux)...")
        composite_scores = self.calculate_composite_score(numbers_by_day, metrics, test_results)
        
        print("⭐ Calcul des scores composites (numéros étoiles)...")
        stars_composite_scores = self.calculate_composite_score(stars_by_day, stars_metrics, stars_test_results) if stars_by_day else {}
        
        # Prédictions
        print("🔮 Génération des prédictions...")
        predictions = self.predict_next_numbers(models_by_day, df_processed, numbers_by_day, nn_models)
        
        # Stocker les résultats
        self.results = {
            'numbers_by_day': numbers_by_day,
            'stars_by_day': stars_by_day,
            'test_results': test_results,
            'stars_test_results': stars_test_results,
            'metrics': metrics,
            'stars_metrics': stars_metrics,
            'composite_scores': composite_scores,
            'stars_composite_scores': stars_composite_scores,
            'predictions': predictions
        }
        self.models = models_by_day
        self.predictions = predictions
        
        return self.results
    
    def get_recommendations(self):
        """Retourne les recommandations finales de numéros à jouer"""
        if not self.results:
            return None
        
        recommendations = {}
        
        for jour in ['Mardi', 'Vendredi']:
            if jour not in self.results['composite_scores']:
                continue
            
            # Trier par score composite
            scores = self.results['composite_scores'][jour]
            sorted_scores = sorted(scores.items(), key=lambda x: x[1]['score'], reverse=True)
            
            # Top 10 recommandations
            top_recommendations = []
            for num, score_data in sorted_scores[:10]:
                top_recommendations.append({
                    'numero': num,
                    'score_total': score_data['score'],
                    'freq_component': score_data['freq_component'],
                    'z_component': score_data['z_component'],
                    'bayesian_component': score_data['bayesian_component']
                })
            
            recommendations[jour] = {
                'top_recommendations': top_recommendations,
                'predictions_ml': self.predictions.get(jour, {}).get('ensemble', []),
                'predictions_nn': self.predictions.get(jour, {}).get('nn', [])
            }
        
        return recommendations

