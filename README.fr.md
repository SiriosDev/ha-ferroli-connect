<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/dark_logo.png">
    <img alt="Ferroli Connect" src="https://raw.githubusercontent.com/SiriosDev/ha-ferroli-connect/main/custom_components/ferroli_connect/brand/logo.png" width="300">
  </picture>
</div>
<br>
<div align="center">

[![Dernière version](https://img.shields.io/github/v/release/SiriosDev/ha-ferroli-connect?label=release&style=for-the-badge)][RELEASE_URL]
[![Licence](https://img.shields.io/github/license/SiriosDev/ha-ferroli-connect?style=for-the-badge)][LICENSE_URL]
[![Compatible avec Home Assistant 2026.12](https://img.shields.io/badge/Home%20Assistant-2026.12-blue?style=for-the-badge)][HA_URL]

[![Release Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/release-source.yml?style=for-the-badge&label=Release)][RELEASE_WF_URL]
[![HACS Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/hacs.yml?style=for-the-badge&label=HACS)][HACS_WF_URL]
[![Hassfest Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/hassfest.yml?style=for-the-badge&label=Hassfest)][HASSFEST_WF_URL]
[![Error Catalogue Workflow Status](https://img.shields.io/github/actions/workflow/status/SiriosDev/ha-ferroli-connect/validate-error-catalogues.yml?style=for-the-badge&label=Catalogues)][ERROR_WF_URL]

</div>

[HA_URL]: https://home-assistant.io/
[LICENSE_URL]: https://github.com/SiriosDev/ha-ferroli-connect/blob/main/LICENSE
[RELEASE_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/release.yml
[RELEASE_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/release-source.yml
[HACS_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/hacs.yml
[HASSFEST_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/hassfest.yml
[ERROR_WF_URL]: https://github.com/SiriosDev/ha-ferroli-connect/actions/workflows/validate-error-catalogues.yml

# Ferroli Connect pour Home Assistant

[🇬🇧English](README.md) | [🇪🇦Español](README.es.md) | [🇮🇹Italiano](README.it.md) | 🇫🇷Français | [🇬🇷Ελληνικά](README.el.md) | [🇵🇱Polski](README.pl.md) | [🇷🇴Română](README.ro.md)

> Un grand merci à [@netcraker01](https://github.com/netcraker01) pour avoir créé l’intégration d’origine et posé les fondations de ce projet.

**Connectez votre chaudière et vos thermostats Ferroli Connect à Home Assistant : consultez les températures et l’état, gérez les consignes et, en option, envoyez des programmes hebdomadaires.**

## Fonctionnalités

Connectez votre compte Ferroli Connect à Home Assistant pour consulter au même
endroit les informations de votre chaudière et de vos thermostats :

- Surveillez et modifiez les températures ambiantes et de l’eau, ainsi que
  l’état du thermostat.
  - Consultez notamment l’activité et la modulation du brûleur, ainsi que les
    codes d’erreur accompagnés de descriptions.
- Consultez et modifiez les programmes hebdomadaires depuis un panneau dédié ou
  une carte de tableau de bord.

> [!TIP]
>
> Ces valeurs sont fournies à titre indicatif uniquement ;
> référez-vous toujours au matériel utilisé et aux instructions
> du fabricant. Les fonctionnalités disponibles peuvent varier
> en fonction des données fournies par la chaudière.

## Installation

Vous avez besoin de Home Assistant et d’un compte Ferroli Connect associé à au
moins un appareil visible dans l’application. Home Assistant doit pouvoir
accéder aux services Ferroli Connect. L’intégration a été testée avec Home
Assistant Core 2026.10.x ; aucune version minimale n’est actuellement déclarée.

### 1. Installation depuis Marketplace

1. Ouvrez **Marketplace** dans Home Assistant.
2. Recherchez **Ferroli Connect**.
3. Ouvrez la fiche de l’intégration et sélectionnez **Installer**.
4. Suivez les instructions pour terminer la configuration ou redémarrer Home Assistant.

Si l’intégration n’apparaît pas, ajoutez
`https://github.com/SiriosDev/ha-ferroli-connect` dans
**Marketplace → Ajouter depuis un lien**. Téléchargez ensuite Ferroli Connect
et, si nécessaire, redémarrez Home Assistant.

### 2. Installation avec HACS (2026.11 et versions antérieures)

Si Ferroli Connect n’est pas disponible dans Marketplace, vous pouvez utiliser
HACS :

1. Ouvrez **HACS → Intégrations → Explorer et télécharger**.
2. Recherchez **Ferroli Connect**, ouvrez sa page et sélectionnez **Télécharger**.
3. Redémarrez Home Assistant.

Si l’intégration n’apparaît pas, ajoutez
`https://github.com/SiriosDev/ha-ferroli-connect` dans
**HACS → ⋮ → Dépôts personnalisés**, en choisissant la catégorie
**Intégration**. Téléchargez ensuite Ferroli Connect et redémarrez Home Assistant.

### 3. Installation manuelle

1. Téléchargez la dernière version depuis
   [GitHub Releases](https://github.com/SiriosDev/ha-ferroli-connect/releases/latest).
2. Dans le répertoire de configuration de Home Assistant (celui qui contient
   `configuration.yaml`), créez `custom_components` s’il n’existe pas.
3. Copiez le dossier `custom_components/ferroli_connect` des fichiers
   téléchargés dans ce répertoire. Le chemin final doit être
   `custom_components/ferroli_connect/manifest.json`.
4. Redémarrez Home Assistant.

Pour mettre à jour une installation manuelle, remplacez le dossier de
l’intégration par celui de la nouvelle version, puis redémarrez Home Assistant.

## Configuration

1. Accédez à **Paramètres → Appareils et services → Ajouter une intégration**.
2. Recherchez **Ferroli Connect**, puis saisissez le nom d’utilisateur et le mot
   de passe de votre compte.
3. Sélectionnez l’appareil à ajouter.
4. Vous pouvez sélectionner le modèle de chaudière pour afficher les
   informations sur les codes d’erreur.

Votre mot de passe sert à vous connecter et n’est pas conservé. Home Assistant
stocke votre nom d’utilisateur et un jeton d’accès pour maintenir la connexion.
Protégez votre configuration Home Assistant et vos sauvegardes.

Si le jeton expire, Home Assistant vous demandera de vous reconnecter. Saisissez
à nouveau vos identifiants Ferroli Connect pour renouveler la connexion.

## Fonctions

### Surveillance

L’intégration crée des entités de surveillance à partir des données transmises
par votre passerelle, votre chaudière et vos thermostats. Certains relevés
dépendent du modèle ou ne sont affichés que lorsque l’appareil fournit une
valeur valide.

| Entité                                | Données affichées                                                                                                                                                                           | Dépend de l’appareil |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------- |
| Thermostat d’ambiance                 | Température ambiante actuelle, température de consigne et états : `Off` (via `State` de l’entité **Climate**) et `Manual`, `Vacation` ou `Schedule` (via `Preset` de l’entité **Climate**). | ❌                   |
| Température ambiante                  | Température actuelle transmise par chaque thermostat.                                                                                                                                       | ❌                   |
| Température de l’eau de chauffage     | Température actuelle de l’eau de chauffage.                                                                                                                                                 | ❌                   |
| Température de l’eau chaude sanitaire | Température actuelle de l’eau chaude sanitaire.                                                                                                                                             | ❌                   |
| Activité du brûleur                   | Indique si le brûleur est allumé.                                                                                                                                                           | ❌                   |
| Modulation du brûleur                 | Taux de modulation du brûleur en pourcentage.                                                                                                                                               | ✔️                   |
| Activité du chauffage                 | Indique si le chauffage est actif.                                                                                                                                                          | ✔️                   |
| Activité de l’eau chaude sanitaire    | Indique si la production d’eau chaude sanitaire est active.                                                                                                                                 | ✔️                   |
| Pression d’eau                        | Pression en bar, si elle est transmise. (Désactivée par défaut.)                                                                                                                            | ✔️                   |
| Erreur de la chaudière                | Indicateur d’erreur avec code et, si disponible, une brève description de l’anomalie, de sa cause et des solutions possibles. [⚠️](#informations-sur-les-erreurs-de-la-chaudière)           | ✔️                   |
| Mode hiver/été                        | Été, hiver ou arrêt (uniquement si l’appareil le prend en charge).                                                                                                                          | ✔️                   |
| Diagnostics de l’appareil             | Identifiants de la passerelle, de la chaudière et des thermostats, versions, signal et autres métadonnées transmises. (Désactivés par défaut.)                                              | ✔️                   |

### Commandes

> [!WARNING]
>
> Les commandes ne sont créées que si l’autorisation correspondante est
> activée lors de la configuration ou dans les options de l’intégration.
> Consultez [Les commandes nécessitent une autorisation explicite](#les-commandes-nécessitent-une-autorisation-explicite)
> pour connaître les autorisations et les plages prises en charge.

| Commande                                         | Fonction                                                                                                                                                               |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Thermostat d’ambiance                            | Définit la température de consigne ambiante et le mode : arrêt (**Mode** de l’entité **Climate**), manuel, vacances et programme (**Preset** de l’entité **Climate**). |
| Consigne de chauffage                            | Définit la consigne de chauffage de la chaudière entre 25 et 85 °C, par incréments de 1 °C.                                                                            |
| Consigne d’eau chaude sanitaire                  | Définit la consigne d’eau chaude sanitaire entre 30 et 65 °C, par incréments de 1 °C.                                                                                  |
| Programme hebdomadaire                           | Modifie et envoie les programmes du thermostat depuis le panneau, la carte de tableau de bord ou les actions ci-dessous.                                               |
| Températures du programme / _zones de chauffage_ | Définit les températures Hors gel, Économique et Confort entre 5 et 35 °C, par incréments de 0,5 °C.                                                                   |

Le relais interne de la chaudière ne peut pas être commandé directement via
Connect™. Cette commande n’est pas proposée.

Selon la manière dont la passerelle traite une commande, celle-ci peut être
transmise sans être appliquée. Pour les changements importants, tels que les
programmes ou les températures de l’eau, vérifiez le résultat après la prochaine
mise à jour des relevés ou après avoir rechargé l’intégration. Pour les
programmes, vous pouvez également utiliser le bouton d’actualisation de la
carte ou du panneau.

#### Programme hebdomadaire

| Détail du programme       | Comportement                                                                                                                |
| ------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Jours et créneaux         | Sept jours, à partir du dimanche, avec 48 créneaux d’une demi-heure par jour.                                               |
| Températures du programme | `1` = T1/Hors gel, `2` = T2/Économique et `3` = T3/Confort. Les températures des trois niveaux sont configurées séparément. |
| Envoi                     | L’envoi d’une semaine complète nécessite les sept jours.                                                                    |

##### Carte et panneau

Après avoir activé l’envoi des programmes, ouvrez **Connect Schedule** dans la
barre latérale de Home Assistant ou ajoutez la carte personnalisée à un tableau
de bord. La carte peut être associée à un thermostat donné.

```yaml
type: custom:ferroli-weekly-schedule
title: Programme de chauffage # facultatif
entity: sensor.thermostat_program_temperature # facultatif ; sélectionnez dans l’éditeur visuel
show_temperatures: false # facultatif ; true par défaut
show_title: false # facultatif ; true par défaut
# device_id: "0123ABCD" # solution de repli héritée pour les tableaux de bord existants ; préférez entity
```

| Option YAML                        | Obligatoire | Description                                                                                                                                                                                        |
| ---------------------------------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `type`                             | Oui         | Doit être `custom:ferroli-weekly-schedule`.                                                                                                                                                        |
| `title`                            | Non         | Modifie le titre de la carte.                                                                                                                                                                      |
| `show_title`                       | Non         | Affiche le titre de la carte. Par défaut : `true` ; cette option ne modifie pas la barre de titre du panneau.                                                                                      |
| `entity`                           | Non         | Sélectionne le capteur de température programmée d’un thermostat. Une fois défini, le sélecteur de thermostat de la carte est masqué. Vous pouvez aussi le choisir dans l’éditeur visuel.          |
| `device_id`                        | Non         | Solution de repli héritée pour les tableaux de bord existants. Préférez `entity` pour les nouvelles cartes.                                                                                        |
| `show_temperatures`                | Non         | Affiche les commandes de température T1/T2/T3 près du sélecteur de jour. La valeur par défaut est `true`.                                                                                          |
| `show_active_slot`                 | Non         | Met en évidence le créneau actuel de trente minutes. Activé par défaut ; vous pouvez le désactiver dans l’éditeur visuel ou définir `false`.                                                       |
| `t1_color`, `t2_color`, `t3_color` | Non         | Personnalisent les couleurs T1, T2 et T3. Définissez chaque couleur comme une liste RGB (par exemple `[52, 152, 219]`) ; les couleurs du thème Home Assistant sont utilisées si elles sont omises. |
| `active_slot_color`                | Non         | Définit la couleur de mise en évidence du créneau actif sous forme de liste RGB (par exemple `[46, 125, 50]`). Si elle est omise, la couleur du thème Home Assistant est utilisée.                 |

| Fonction de la carte/du panneau | Comportement                                                                                                                                                                                             |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Sélecteur de thermostat         | Choisissez un thermostat à partir de son entité de programme. Le sélecteur est masqué automatiquement si un seul thermostat est configuré pour la carte.                                                 |
| Sélecteur de jour               | Choisissez un jour de la semaine, du dimanche au samedi. Le jour actuel est affiché par défaut.                                                                                                          |
| Commandes de température        | Définissez les températures T1/Hors gel, T2/Économique et T3/Confort à côté du sélecteur de jour. La carte peut masquer ces commandes avec `show_temperatures: false` ; le panneau les affiche toujours. |
| Éditeur visuel                  | Permet de configurer la mise en évidence de l’heure active et les couleurs T1/T2/T3 et de mise en évidence.                                                                                              |
| Barre du panneau                | Affiche le titre du panneau et un bouton de retour ; l’actualisation reste à droite.                                                                                                                     |
| Actualiser                      | Actualise les données du programme.                                                                                                                                                                      |
| Modifier le programme           | Modifiez les créneaux d’une demi-heure avec **T1 – Hors gel**, **T2 – Économique** ou **T3 – Confort**. Faites glisser ou cliquez sur les zones pour les modifier.                                       |
| Modifier la température         | Modifiez la température de **T1 – Hors gel**, **T2 – Économique** ou **T3 – Confort**.                                                                                                                   |

##### Actions

Ces services avec réponse sont disponibles lorsque l’envoi des programmes est
activé. Sélectionnez l’appareil thermostat dans Home Assistant ; les valeurs
du programme sont `1` pour T1, `2` pour T2 et `3` pour T3.

| Service                             | Champs et comportement                                                                                                                            |
| ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ferroli_connect.set_schedule`      | Nécessite les listes des sept jours, chacune contenant exactement 48 valeurs (`1`, `2` ou `3`). Envoie le programme complet.                      |
| `ferroli_connect.set_schedule_slot` | Nécessite un jour, un indice de créneau de début (`0`–`47`) et une valeur (`1`–`3`). Un indice de fin inclusif facultatif modifie toute la plage. |
| `ferroli_connect.read_schedule`     | Lit un jour sélectionné ou le programme hebdomadaire complet. Le délai d’attente facultatif est de 1 à 120 secondes (10 par défaut).              |

##### `ferroli_connect.set_schedule`

| Champ               | Obligatoire | Description                                                                                                                                                                                                                    |
| ------------------- | ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Appareil cible      | Oui         | Sélectionnez l’appareil thermostat dans Home Assistant.                                                                                                                                                                        |
| `sunday`–`saturday` | Oui         | Fournissez les sept listes journalières. Chacune doit contenir exactement 48 valeurs d’une demi-heure : `1` pour T1/Hors gel, `2` pour T2/Économique ou `3` pour T3/Confort. Les listes suivent l’ordre du dimanche au samedi. |

Exemple :

```yaml
service: ferroli_connect.set_schedule
target:
  device_id: "0123ABCD"
data:
  sunday:
    - 1 # 00:00–00:30
    - 2 # 00:30–01:00
    - 3 # 01:00–01:30
    # ... 45 autres valeurs ...
  monday: # Identique à sunday
  tuesday: # Identique à sunday
  wednesday: # Identique à sunday
  thursday: # Identique à sunday
  friday: # Identique à sunday
  saturday: # Identique à sunday
```

##### `ferroli_connect.set_schedule_slot`

| Champ          | Obligatoire | Description                                                                                       |
| -------------- | ----------- | ------------------------------------------------------------------------------------------------- |
| Appareil cible | Oui         | Sélectionnez l’appareil thermostat dans Home Assistant.                                           |
| `day`          | Oui         | Jour à modifier : `sunday`, `monday`, `tuesday`, `wednesday`, `thursday`, `friday` ou `saturday`. |
| `start_time`   | Oui         | Indice du créneau d’une demi-heure, de `0` à `47` ; par exemple, `13` correspond à 06:30.         |
| `end_time`     | Non         | Indice facultatif du dernier créneau inclus, de `0` à `47`.                                       |
| `value`        | Oui         | Niveau de température : `1` pour T1/Hors gel, `2` pour T2/Économique ou `3` pour T3/Confort.      |

Exemple :

```yaml
service: ferroli_connect.set_schedule_slot
target:
  device_id: "0123ABCD"
data:
  day: monday
  start_time: 13
  end_time: 16 # facultatif, inclusif ; omettez-le pour ne modifier que le créneau 13
  value: 2
```

Le service utilise un programme valide connu pour ce jour. Si aucune base
n’est disponible, il lit d’abord le jour avant de modifier le créneau demandé.

### Informations sur les erreurs de la chaudière

Les catalogues de codes d’erreur sont facultatifs. Dans le flux de
configuration, le sélecteur affiche les chaudières disponibles sous la forme
`<fabricant> - <nom de chaudière>`.

<details>
<summary>Ferroli</summary>

- [Bluehelix Hitech Rrt C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json)
- ⚠️⚠️ **Non testé sur des chaudières réelles, mais devrait fonctionner** ⚠️⚠️
- [Atlas D](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d.json)
- [Atlas D Eco 30 42 K 100 130 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_30_42_k_100_130_unit.json)
- [Atlas D Eco 56 Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_56_unit.json)
- [Atlas D Eco Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_si_unit.json)
- [Atlas D Eco Unit](custom_components/ferroli_connect/error_codes/Ferroli/atlas_d_eco_unit.json)
- [Bluehelix Alpha C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_alpha_c.json)
- [Bluehelix Hitech B 34 K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_b_34_k_50.json)
- [Bluehelix Hitech Rrt H 2022](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_h_2022.json)
- [Bluehelix Hitech Rrt H 2025](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_h_2025.json)
- [Bluehelix Hitech Rrt K 50](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_k_50.json)
- [Bluehelix Theta 24 C](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_theta_24_c.json)
- [Divatech D Ln C](custom_components/ferroli_connect/error_codes/Ferroli/divatech_d_ln_c.json)
- [Silent D Eco 30 Cond K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_k_100_unit.json)
- [Silent D Eco 30 Cond Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_si_unit.json)
- [Silent D Eco 30 Cond Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_cond_unit.json)
- [Silent D Eco 30 K 100 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_k_100_unit.json)
- [Silent D Eco 30 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_si_unit.json)
- [Silent D Eco 30 Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_30_unit.json)
- [Silent D Eco 40 Si Unit](custom_components/ferroli_connect/error_codes/Ferroli/silent_d_eco_40_si_unit.json)
- ⚠️⚠️ **Non testé sur des chaudières réelles, peut ne pas fonctionner correctement** ⚠️⚠️
- [Force W](custom_components/ferroli_connect/error_codes/Ferroli/force_w.json)
- [Mach](custom_components/ferroli_connect/error_codes/Ferroli/mach.json)
- [Opera](custom_components/ferroli_connect/error_codes/Ferroli/opera.json)

</details>

> [!WARNING]
>
> Les descriptions sont fournies à titre indicatif et ne constituent pas un
> diagnostic. Consultez toujours le manuel officiel de la chaudière et de la
> passerelle et/ou un technicien qualifié. Confirmer une réparation dans Home
> Assistant ferme uniquement la notification ; cela n’envoie aucune commande
> à la chaudière et ne vérifie pas que la panne a été résolue.

<details>
<summary>Contribuer à un catalogue de codes d’erreur</summary>

Votre modèle de chaudière ne figure pas dans la liste ? Aidez à enrichir les
catalogues en contribuant à un fichier JSON respectant la structure d’un
[catalogue existant](custom_components/ferroli_connect/error_codes/Ferroli/bluehelix_hitech_rrt_c.json),
avec son champ racine `name` et ses sections localisées `definitions`,
`extras` et `codes`. Placez-le dans le dossier du fabricant ; le sélecteur
découvre automatiquement les catalogues. Ouvrez une pull request avec le
catalogue. Si vous avez besoin d’aide, ouvrez une
[issue](https://github.com/SiriosDev/ha-ferroli-connect/issues).
Consultez le [guide de contribution](CONTRIBUTING.md) pour connaître les
exigences de structure, de sources et de validation.

</details>

## Les commandes nécessitent une autorisation explicite

En raison de leur nature et de leur impact potentiel sur votre installation,
toute commande nécessite une autorisation explicite avant de pouvoir être
utilisée. L’ajout de l’intégration active uniquement la lecture des données.
**Aucune commande n’est autorisée automatiquement.**

Lors de la configuration de l’appareil, cochez explicitement chaque option
souhaitée ou ouvrez ultérieurement **Paramètres → Appareils et services →
Ferroli Connect → Configurer** pour l’activer. Les trois autorisations sont
indépendantes :

- **« Je comprends, activer le contrôle du thermostat »** — ajoute les
  commandes de température et de mode du thermostat d’ambiance.
- **« Je comprends, activer le contrôle des consignes de la chaudière »** —
  ajoute les commandes de consigne du chauffage et de l’eau chaude sanitaire.
- **« Je comprends, activer l’envoi du programme et des températures T1/T2/T3 »**
  — ajoute les commandes de température du programme, l’éditeur et l’envoi du
  programme.

Si une option n’est pas cochée, les commandes correspondantes ne sont pas
créées. Vous pouvez modifier ces choix ultérieurement dans **Configurer**.

Le contrôle du thermostat prend en charge les modes **Chauffage/Arrêt** et les
préréglages **Manuel**, **Vacances** et **Programme**.

Plages de consigne prises en charge :

- chauffage : **25–85 °C**, par incréments de 1 °C ;
- eau chaude sanitaire : **30–65 °C**, par incréments de 1 °C ;
- température ambiante : **5–35 °C**, par incréments de 0,5 °C ;
- températures de programme T1/T2/T3 : **5–35 °C**, par incréments de 0,5 °C.

## Confidentialité et limitations

- L’intégration communique avec les services cloud Ferroli Connect ; aucun
  broker MQTT local n’est à configurer.
- Cette intégration se connecte aux mêmes serveurs que l’application Ferroli
  Connect. Comme l’application, son fonctionnement dépend directement d’une
  connexion Internet à ces services. Si vous avez l’expérience technique et le
  matériel nécessaires pour mettre en place une redirection DNS, vous pouvez
  utiliser cette alternative locale :

  [![Dépôt GitHub de l’alternative locale](https://img.shields.io/badge/github-josesblas%2Fferroli--connect-18bcf2?style=for-the-badge)](https://github.com/josesblas/ferroli-connect)

  [![Lien direct vers l’alternative locale dans Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=josesblas&repository=ferroli-connect)

- Votre mot de passe n’est pas conservé, mais le jeton d’accès l’est. Protégez
  les fichiers et les sauvegardes de Home Assistant.
- Il s’agit d’un projet communautaire ; toutes les combinaisons de chaudière,
  thermostat et micrologiciel n’ont pas été vérifiées.
- La commande du relais de chaudière et la consultation de l’historique des
  alarmes ne sont pas disponibles.
- Les traductions de l’interface Home Assistant sont disponibles en anglais,
  espagnol, italien, français, grec, polonais et roumain.

Pour plus de détails sur les services, les limites du protocole et les tests,
consultez la [référence technique](docs/TECHNICAL.md) (en anglais).

## Dépannage

- **Identifiants invalides :** vérifiez votre nom d’utilisateur et votre mot de
  passe Ferroli Connect, puis réessayez. Si l’intégration est déjà configurée,
  terminez la réauthentification demandée par Home Assistant.
- **Aucun appareil trouvé :** vérifiez que le compte dispose d’un appareil
  enregistré et visible dans l’application Ferroli Connect.
- **Entités indisponibles :** vérifiez la connexion Internet de Home Assistant
  et l’accessibilité de l’appareil via Ferroli Connect. La disponibilité des
  entités dépend des données transmises par l’appareil.
- **Une commande est refusée :** vérifiez que l’option de commande
  correspondante est activée.
Pour signaler un problème, ouvrez une
[issue GitHub](https://github.com/SiriosDev/ha-ferroli-connect/issues) et
indiquez le modèle de chaudière ainsi que les versions de Home Assistant et de
l’intégration. Supprimez les mots de passe, jetons et identifiants des journaux
avant de les partager. Choisissez le formulaire d’issue approprié et consultez
le [guide de contribution](CONTRIBUTING.md) avant d’ouvrir une pull request.

## Utilisation de l’IA

La phase de rétro-ingénierie de cette intégration a été réalisée entièrement
avec l’aide de l’IA et sans supervision humaine dédiée. L’IA a également été
utilisée pour rechercher des sources et de la documentation, rédiger des
messages de commit et assister l’écriture du code pendant le développement.
Les conclusions sur le protocole peuvent être incomplètes ou dépendre de
l’appareil ; tout comportement non vérifié doit être traité avec prudence,
contrôlé si possible sur du matériel compatible et signalé dans une issue en
cas de divergence.

## Licence et marques

Ferroli Connect Cloud est distribué sous la
[licence MIT](LICENSE).

## Avertissement

Ferroli, Ferroli Connect, Topband et MXCHIP sont des marques commerciales ou
des marques déposées appartenant à leurs propriétaires respectifs.

Ferroli Connect Cloud est un projet libre, indépendant et développé par la
communauté. Il n’est ni affilié à, ni approuvé ou financé par, ni officiellement
associé à Ferroli, Topband, MXCHIP ou leurs filiales.

Toutes les marques, tous les logos, noms de produits et noms commerciaux
mentionnés dans ce projet sont la propriété de leurs détenteurs respectifs et
sont utilisés uniquement à des fins d’identification et de compatibilité.

L’utilisation de ces marques n’implique aucun partenariat, soutien ou
autorisation de la part de leurs propriétaires.

Les contributeurs et responsables de ce projet ne sont pas responsables des
problèmes, dommages ou préjudices aux personnes et aux biens pouvant résulter
de l’utilisation de cette intégration. Les utilisateurs sont invités à faire
preuve de prudence et à suivre la documentation officielle ainsi que les
recommandations de Ferroli, de techniciens professionnels et des autres parties
concernées.
