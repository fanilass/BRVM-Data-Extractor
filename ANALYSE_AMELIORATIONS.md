# Analyse de l’application et améliorations

## Constats de la revue

1. **Confusion entre absence de bulletin et incident réseau — impact élevé.** `download_pdf` renvoyait `None` pour les 404, les expirations de délai, les erreurs HTTP et les réponses HTML. L’extraction marquait toutes ces dates `not_found`, puis les ignorait par défaut. Des journées de cotation risquaient ainsi de rester manquantes sans possibilité de reprise automatique.
2. **Dates futures incluses dans les extractions annuelles et mensuelles — impact moyen.** Le générateur créait toutes les dates de l’année, y compris les jours à venir de l’année courante.
3. **Sauvegarde uniquement à la fin d’une longue extraction — impact élevé.** Un arrêt avant la fin perdait à la fois le nouveau cache et les états du journal, malgré la progression affichée.
4. **Réglage de concurrence sans effet — impact moyen.** L’écran proposait de 1 à 5 connexions simultanées, mais l’extraction effectuait les requêtes l’une après l’autre.
5. **Documentation de lancement incohérente — impact moyen.** Le README indiquait `brvm_app_v2.py` et quatre modes; le script fourni est `brvm_app_v3.py` et affiche cinq modes. L’archive ZIP jointe contient également l’ancienne application v2.
6. **Comportements de démonstration dans le code — risque de confusion.** Une fonction appliquait une hausse fictive de 5 % et des instructions achat/vente étaient insérées dans l’extracteur, même si la boucle était vide. La page de signaux conserve une heuristique linéaire plafonnée, qui n’est pas validée hors échantillon.
7. **Cache lié au répertoire courant.** L’application pouvait créer/lire un autre `brvm_data/` selon la façon dont Streamlit était lancé.
8. **Bouton de réextraction annuel destructeur — impact élevé.** Le masque appliqué avant la réextraction gardait les lignes de l’année sélectionnée et supprimait les autres années du cache en mémoire.
9. **Import Excel non normalisé et fusion destructive.** Les dates Excel étaient converties en texte sans format stable, alors que les écrans attendent `JJ/MM/AAAA`. Les cellules vides d’un import pouvaient aussi remplacer par null les champs renseignés du cache.

## Changements appliqués dans v4

- Téléchargement avec trois résultats distincts : PDF obtenu, absence confirmée HTTP 404/410, ou erreur réessayable.
- Journalisation des détails d’erreur et nouvelle tentative automatique des incidents réseau et erreurs de lecture.
- Conversion des anciens états `not_found` v3 en erreurs réessayables, car leur cause n’est pas connue.
- Dates candidates plafonnées à aujourd’hui pour l’année, le mois et l’intervalle.
- Sauvegarde atomique du cache et du journal, avec point de reprise tous les cinq bulletins.
- Retrait de la commande de concurrence qui n’était pas exécutée; mise à jour de l’estimation de durée avec le délai réseau maximal configuré.
- Chemin de données stable, ancré au répertoire du script.
- Suppression de la logique d’achat/vente factice et de la prévision forfaitaire de +5 %.
- Réextraction annuelle non destructive : les données existantes restent disponibles jusqu’à l’arrivée des lignes rafraîchies.
- Normalisation des dates Excel avec refus explicite des lignes illisibles et fusion qui conserve les champs existants quand un import est vide.
- Documentation de lancement v4 et extraction de fonctions calendaires pures dans `brvm_core.py`, accompagnée de tests.

## Limites restantes

- Les dates candidates sont des jours ouvrés moins une liste de jours fériés fixes; ce n’est pas le calendrier officiel BRVM. Les jours fériés mobiles restent des absences confirmées par réponse HTTP.
- Le parseur pdfplumber utilise des positions de colonnes par schéma de document. Les versions de PDF différentes et les documents scannés peuvent échouer; les lignes non reconnues sont marquées comme erreurs réessayables.
- Le cache source et le journal restent en format local Parquet/JSON sans copie de sauvegarde automatique versionnée.
- Les signaux de tendance restent une heuristique non backtestée et doivent être interprétés comme descriptifs.
- La version v4 a été compilée et ses tests calendaires sont fournis. Une exécution Streamlit de bout en bout doit être faite dans un environnement où `requirements.txt` est installé et avec accès au site de la BRVM.


## Correctif complémentaire — délai de connexion aux bulletins récents

Le message `ConnectTimeoutError` indique que l’exécution Streamlit n’a pas établi la connexion TCP à `bfin.brvm.org` avant le délai imparti. L’URL des bulletins répondait lors de la revue du 16 décembre 2026; une panne ponctuelle ou une restriction réseau propre à l’hébergement restent possibles.

Dans le livrable corrigé :
- les requêtes GET vers la liste et les PDF utilisent un délai séparé (8 s de connexion, lecture bornée) et une relance limitée;
- le bouton **Actualiser la liste** invalide le cache de liste (30 minutes);
- les expirations de délai affichent un message compréhensible, un lien vers la source et le rappel que les données déjà enregistrées dans `brvm_data/` restent disponibles.

Cette correction améliore la reprise, mais ne peut pas rendre joignable un serveur BRVM inaccessible depuis le réseau qui héberge Streamlit.
