# Ferroli Connect pour Home Assistant

<p align="center">
  <img src="custom_components/ferroli_connect/brand/logo.png" alt="Ferroli Connect" width="300">
</p>

<p align="center"><strong>Télémétrie cloud et commandes sécurisées pour les systèmes Ferroli Connect.</strong></p>

<p align="center"><a href="README.md">🇬🇧 English</a> · <a href="README.es.md">🇪🇸 Español</a></p>

> **Intégration communautaire non officielle.** Ce projet n'est ni affilié à Ferroli ni approuvé par Ferroli. Il utilise les services cloud Ferroli Connect et un protocole reconstruit à partir de l'application Android.

## Fonctionnalités

- Installation guidée avec HACS et configuration du compte.
- Entité `climate` pour le thermostat : température, consigne, modes Heat/Off et attributs natifs Home Assistant.
- Télémétrie de chaudière via MQTT avec interrogation HTTPS de secours.
- Températures et consignes chauffage/ECS, modulation, activité du brûleur, pression d'eau et codes d'erreur lorsque les données sont disponibles.
- Diagnostic de la passerelle : signal Wi-Fi et firmware.
- Modèle et numéro de série de la chaudière lorsque le cloud Ferroli les fournit.
- Commandes optionnelles des consignes chauffage et ECS, confirmées par une lecture de retour.

## Installation rapide

1. Installez **Ferroli Connect** depuis HACS.
2. Redémarrez Home Assistant.
3. Ouvrez **Paramètres → Appareils et services → Ajouter une intégration**.
4. Recherchez **Ferroli Connect**, connectez-vous et sélectionnez l'appareil.
5. Laissez les commandes désactivées jusqu'à la confirmation d'une télémétrie stable.

Dépôt personnalisé de secours : `https://github.com/netcraker01/ha-ferroli-connect`, catégorie **Integration**.

## Entités

| Entité | Plateforme | Rôle |
| --- | --- | --- |
| Thermostat d'ambiance | `climate` | Température, consigne effective et modes Heat/Off |
| Chauffage actif | `binary_sensor` | Activité de la chaudière |
| Températures chauffage/ECS | `sensor` | Températures actuelles |
| Modulation | `sensor` | Pourcentage de modulation |
| Pression d'eau | `sensor` | Pression fournie par le protocole chaudière |
| Code d'erreur | `sensor` | Code brut/affiché si disponible |
| Diagnostic passerelle | `sensor` | Signal Wi-Fi et firmware |
| Métadonnées chaudière | `sensor` | Modèle et numéro de série fournis par le cloud |
| Consignes chauffage/ECS | `sensor`, `number` optionnel | Lecture et commandes protégées |

Les entités `number` apparaissent uniquement après activation de l'option de sécurité correspondante.

## Sécurité et limites

- La télémétrie est en lecture seule par défaut.
- Les commandes nécessitent une activation explicite et un état récent connu.
- Aucune mise à jour optimiste : chaque écriture doit être confirmée par la télémétrie.
- Les métadonnées cloud incomplètes ne sont pas devinées. Un modèle ou numéro de série vide reste indisponible.
- Le programme hebdomadaire 7×48, les plages horaires, la commande du relais principal et les modes ECS/été ne sont pas implémentés.

Plages prises en charge : ambiance 5–35 °C, chauffage 25–85 °C, ECS 30–65 °C. Les consignes chaudière utilisent un pas de 1 °C.

## Confidentialité et dépannage

Le mot de passe sert à l'authentification et à la réauthentification, mais n'est pas stocké. Home Assistant conserve l'utilisateur, le jeton et les métadonnées sélectionnées dans l'entrée de configuration. Protégez les fichiers et sauvegardes Home Assistant.

Pour activer les logs :

```yaml
logger:
  logs:
    custom_components.ferroli_connect: debug
```

Si une entité est indisponible, vérifiez l'accès HTTPS/MQTT et les logs de l'intégration. L'absence de modèle ou de numéro de série peut simplement signifier que le cloud Ferroli renvoie ces champs vides.

## Compatibilité et licence

La version actuelle a été validée avec Home Assistant Core 2026.12.x. La compatibilité dépend du compte, du récepteur et des données renvoyées par Ferroli ; tous les modèles n'ont pas été vérifiés.

Consultez le [README anglais](README.md) pour les détails techniques et le développement. Licence [MIT](LICENSE).
