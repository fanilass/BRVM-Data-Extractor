# BRVM Data Extractor v4

Application Streamlit d’extraction et d’analyse des Bulletins Officiels de la Cote de la BRVM.

## Installation et lancement

Python 3.10 ou plus récent est recommandé.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run brvm_app_v4.py
```

Le dossier `brvm_data/` est recherché à côté du script, indépendamment du répertoire courant du terminal. Le livrable conserve une copie du cache Parquet et du journal fournis avec votre projet. Sauvegardez ces fichiers avant toute suppression ou nouvelle extraction.

## Accès depuis un téléphone Android ou iPhone

L’application est une application web Streamlit. Pour l’ouvrir sur un téléphone, déployez-la sur un serveur accessible depuis Internet avec une adresse HTTPS, puis ouvrez cette adresse dans le navigateur du téléphone. Un lancement sur votre ordinateur (`localhost`) n’est accessible que sur cet ordinateur; le serveur Python doit rester démarré pour que le téléphone utilise l’application. Les fichiers Parquet et le journal restent sur le serveur.

- **Android** : ouvrez l’adresse dans Chrome, puis choisissez **⋮ → Installer l’application** ou **Ajouter à l’écran d’accueil**.
- **iPhone/iPad** : ouvrez l’adresse dans Safari, touchez **Partager → Sur l’écran d’accueil**.

Cette installation ajoute un raccourci plein écran vers le site; ce n’est pas une application native et l’interface ne fonctionne pas hors ligne. Utilisez une adresse HTTPS publique pour un accès mobile fiable.

## Dépannage de la connexion BRVM

Le mode **Bulletins récents** contacte `https://bfin.brvm.org/boc/boc_jour.aspx`. L’application utilise maintenant un délai de connexion de 8 secondes, une relance automatique, puis affiche un diagnostic lisible. Le bouton **Actualiser la liste** vide le cache de 30 minutes et relance la requête.

Si le délai expire encore, cela signale généralement un incident réseau temporaire ou une restriction de sortie réseau sur la machine qui exécute Streamlit. Le navigateur de votre ordinateur et le serveur Streamlit peuvent avoir des accès réseau différents. Les extractions déjà enregistrées dans `brvm_data/` restent disponibles. Les modes par mois, année et intervalle peuvent être utilisés; les nouveaux téléchargements nécessitent toutefois un accès au serveur BRVM.

La page officielle des bulletins est : https://bfin.brvm.org/boc/boc_jour.aspx.

## Modes

- **Bulletins récents** : lit la page officielle et importe les bulletins listés.
- **Mois spécifique** : teste les jours ouvrés du mois choisi, jusqu’à aujourd’hui.
- **Année complète** : teste les jours ouvrés de l’année, sans tenter les dates futures.
- **Intervalle de dates** : teste les jours ouvrés entre deux dates, limitées à aujourd’hui.
- **Import Excel** : ajoute les lignes d’un fichier Excel compatible au cache.

Les jours ouvrés sont des dates candidates, pas un calendrier certifié des séances BRVM. Les fêtes mobiles, fermetures exceptionnelles et jours sans publication ne peuvent être confirmés qu’après réponse du serveur. Seuls les statuts HTTP 404/410 sont enregistrés comme bulletin absent; les erreurs réseau, réponses non PDF et PDF sans lignes reconnues sont conservés comme erreurs réessayables.

## Données et contrôles

- `brvm_data/extracted_data.parquet` contient les observations extraites.
- `brvm_data/extraction_log.json` conserve l’état par date et est sauvegardé avec le cache par lots de cinq dates.
- Les écritures utilisent un fichier temporaire remplacé après écriture afin de réduire le risque de fichier partiel.
- Les anciennes lignes `not_found` du journal v3 sont ambiguës (l’ancien code confondait absence et erreur réseau) et deviennent réessayables.
- Lors d’une fusion avec le cache, les cellules Excel vides ne remplacent plus les valeurs déjà présentes pour le même jour et le même titre.
- Les dates Excel sont converties au format `JJ/MM/AAAA`; l’import est refusé si une date ne peut pas être interprétée.
- Le parseur dépend de tableaux PDF lisibles par pdfplumber et de positions de colonnes connues. Vérifiez les valeurs contre le PDF source, surtout après un changement de format.
- Les signaux techniques reposent sur une heuristique de tendance plafonnée, sans backtest. Ils sont exploratoires et ne constituent ni une prévision validée ni un conseil financier.

## Tests

```powershell
python -m unittest discover -s tests -v
```

Les tests couvrent la conversion de dates et la génération des dates candidates, y compris les bornes temporelles.
