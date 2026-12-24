# 🔥 Ferroli Connect pour Home Assistant

<p align="center">
  <img src="custom_components/ferroli_connect/brand/logo.png" alt="Ferroli Connect Community Integration" width="700">
</p>

<p align="center"><strong>Intégrez votre thermostat et votre chaudière Ferroli Connect dans un tableau de bord Home Assistant clair et sécurisé.</strong></p>

<p align="center"><a href="README.md">🇬🇧 English</a> · <a href="README.es.md">🇪🇸 Español</a></p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/netcraker01/ha-ferroli-connect?style=for-the-badge&label=LATEST%20RELEASE" alt="Dernière release">
  <img src="https://img.shields.io/badge/license-MIT-22c55e?style=for-the-badge" alt="Licence MIT">
</p>

> **Intégration communautaire non officielle.** Ce projet n'est ni affilié à Ferroli ni approuvé par Ferroli. Il utilise les services cloud Ferroli Connect et un protocole reconstruit à partir de l'application Android.

<p align="center"><img src="docs/architecture.svg" alt="Architecture Ferroli Connect" width="100%"></p>

## ✨ Fonctionnalités

Connectez votre compte Ferroli à Home Assistant pour réunir l'ambiance, la chaudière et la passerelle :

| Zone | Inclus |
| --- | --- |
| **Ambiance** | Température, consigne effective, mode Heat/Off et attributs natifs |
| **Chaudière** | Températures et consignes chauffage/ECS, modulation, activité, pression et erreurs |
| **Passerelle** | Signal Wi-Fi, firmware, métadonnées, reconnexion MQTT et secours HTTPS |
| **Commandes** | Consignes optionnelles, validées avant envoi et confirmées par lecture retour |

<p align="center"><img src="docs/entity-map.svg" alt="Carte des entités Ferroli Connect" width="100%"></p>

## 🚀 Installation

### Option 1 — Home Assistant / HACS

1. Ouvrez **HACS** dans Home Assistant.
2. Recherchez **Ferroli Connect**.
3. Sélectionnez **Télécharger** puis redémarrez Home Assistant.

### Option 2 — Dépôt personnalisé

Si l'intégration n'est pas listée, ajoutez `https://github.com/netcraker01/ha-ferroli-connect` comme dépôt personnalisé de catégorie **Integration**. Téléchargez l'intégration puis redémarrez Home Assistant.

### Option 3 — Installation manuelle

1. Téléchargez la dernière [release GitHub](https://github.com/netcraker01/ha-ferroli-connect/releases).
2. Copiez `custom_components/ferroli_connect` dans le dossier `custom_components` de Home Assistant.
3. Redémarrez Home Assistant.

## ⚙️ Configuration

1. Ouvrez **Paramètres → Appareils et services → Ajouter une intégration**.
2. Recherchez **Ferroli Connect**.
3. Saisissez votre identifiant et votre mot de passe.
4. Sélectionnez l'appareil.
5. Laissez les commandes désactivées jusqu'à confirmation d'une télémétrie stable.

Le mot de passe sert à l'authentification et à la réauthentification, mais n'est pas stocké. Home Assistant conserve l'utilisateur, le jeton et les métadonnées sélectionnées. Protégez vos sauvegardes.

## 📊 Entités de supervision

| Entité | Plateforme | Données |
| --- | --- | --- |
| Thermostat d'ambiance | `climate` | Température, consigne et état Heat/Off |
| Chauffage actif | `binary_sensor` | Activité de la chaudière |
| Températures chauffage/ECS | `sensor` | Températures actuelles |
| Modulation | `sensor` | Pourcentage de modulation |
| Pression d'eau | `sensor` | Pression fournie par la chaudière |
| Code d'erreur | `sensor` | Code brut/affiché si disponible |
| Diagnostic passerelle | `sensor` | Signal Wi-Fi et firmware |
| Métadonnées chaudière | `sensor` | Modèle et numéro de série fournis par Ferroli |
| Consignes | `sensor` | Valeurs confirmées par lecture |

Les identifiants sont attribués par Home Assistant. Une donnée absente du cloud reste indisponible : elle n'est jamais inventée.

## 🎛️ Commandes avec autorisation explicite

Ajouter l'intégration active uniquement les lectures. Dans **Configurer**, vous pouvez activer séparément :

- Température et mode Heat/Off du thermostat.
- Consignes chauffage et ECS.

Chaque écriture vérifie l'état actuel et la plage autorisée, envoie la commande et ne met à jour Home Assistant qu'après une télémétrie correspondante.

Plages : ambiance **5–35 °C**, chauffage **25–85 °C**, ECS **30–65 °C**. Les consignes chaudière utilisent un pas de 1 °C. Le relais principal n'est pas exposé.

## 🛡️ Sécurité, confidentialité et limites

- La télémétrie est en lecture seule par défaut.
- Les paquets inconnus et métadonnées incomplètes sont rejetés.
- MQTT utilise TLS et renouvelle les identifiants après reconnexion.
- Le programme hebdomadaire 7×48 et ses plages ne sont pas implémentés.
- Le relais chaudière et le mode ECS/été ne sont pas exposés.
- Modèle et numéro de série restent indisponibles lorsque le cloud Ferroli renvoie des champs vides.
- La compatibilité dépend du récepteur, du compte et des données Ferroli ; tous les modèles n'ont pas été vérifiés.

## 🧰 Dépannage

```yaml
logger:
  logs:
    custom_components.ferroli_connect: debug
```

| Symptôme | Action |
| --- | --- |
| `invalid_auth` | Vérifiez les identifiants et réauthentifiez-vous |
| `no_devices` | Confirmez qu'un appareil est visible dans le compte |
| Entités indisponibles | Vérifiez l'accès HTTPS/MQTT et les logs |
| Modèle/numéro indisponibles | Le cloud peut renvoyer ces champs vides |
| Écriture refusée | Activez l'option de sécurité et confirmez la télémétrie |

Ouvrez une issue avec les versions et des logs sans secrets. Ne partagez jamais les mots de passe, jetons ou identifiants MQTT.

## 🧪 Développement et contribution

Les tests sont hors ligne et ne contactent ni le cloud Ferroli ni MQTT :

```bash
python3 -m pytest -q
```

Les rapports, améliorations de documentation et preuves de protocole vérifiables sont les bienvenus. Licence [MIT](LICENSE).

## ⚠️ Avertissement

Vérifiez toujours les changements critiques sur l'équipement physique et suivez la documentation officielle Ferroli ainsi que les conseils d'un technicien qualifié.
