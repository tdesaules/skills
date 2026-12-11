---
name: sortie
description: À utiliser pour « crée une issue Sortie GitHub pour… » et les demandes équivalentes de création d’un nouveau ticket prêt pour Sortie. Ne couvre pas les brouillons, la remise en file de tickets existants ni la réalisation du travail.
---

# Créer une issue Sortie GitHub

La demande autorise la création d’une issue avec le label qui déclenche le worker. Le ticket doit être exécutable sans accès à la conversation.

## Vérifier la Definition of Ready (DoR)

- Identifier le dépôt, ses instructions et l’instance qui le surveille. Lire sa documentation ou son template source, jamais le workflow privé rendu avec ses secrets.
- Vérifier le label d’entrée et les éventuels filtres de sélection. Dans `tdesaules/chez-moi`, voir `.chezmoidata/sortie.yaml` et `dot_config/sortie/private_WORKFLOW.md.tmpl`. Ne pas transposer les labels à un autre dépôt.
- Chercher un doublon avec `gh issue list -R OWNER/REPO --state open --search "…"`. Si le travail est déjà suivi, rendre le lien sans modifier ni relancer le ticket.
- Confirmer que le résultat attendu est observable, le périmètre borné, les prérequis disponibles et les dépendances bloquantes levées. Vérifier les chemins et commandes dans le dépôt. S’il manque une décision indispensable, poser la question précise avant de publier.

## Rédiger le corps

Titre dans la langue du demandeur : **verbe + résultat concret**. Remplir les rubriques suivantes avec des informations propres à la tâche, sans texte de remplissage ni secrets :

1. **Contexte et objectif** — comportement actuel, changement attendu et raison. Pour un bug, préciser les étapes de reproduction connues.
2. **Périmètre et réalisation** — composants concernés, étapes utiles, contraintes et hors périmètre. Distinguer une exigence d’une piste technique ; laisser au worker les choix non imposés.
3. **DoR** — indiquer les prérequis vérifiés et les références utiles (fichiers, décisions, tickets liés).
4. **Critères d’acceptation** — cases non cochées décrivant ce qu’un utilisateur ou un relecteur pourra constater.
5. **Tests et attendus** — pour chaque critère, associer un scénario ou une commande à un résultat attendu. Inclure un cas d’échec ou de non-régression si pertinent. Ne jamais présenter ces tests comme déjà réussis.
6. **Livrables et Definition of Done (DoD)** — préciser ce que le worker devra remettre : changement vérifiable, résultats réels des contrôles, limites restantes et mode de remise prévu par le dépôt. Dans `tdesaules/chez-moi` : résumé et SHA d’un commit local pour revue, sans push ni PR.

## Publier et vérifier

Vérifier les labels existants (`gh label list -R OWNER/REPO`). Appliquer le label d’entrée dès la création, par exemple `sortie-ready` sur `tdesaules/chez-moi`. Ajouter un label thématique uniquement s’il existe et s’applique. Ne pas créer de labels ni attribuer `sortie-in-progress`, `sortie-review` ou `sortie-done` à la création.

Utiliser `gh issue create -R "$repo" --title "$titre" --body-file "$fichier" --label "$entree"` avec le Markdown en fichier ou sur stdin. Ne pas interpoler le contenu dans une commande shell. Relire l’issue via `gh issue view URL --json url,title,labels,state`, puis rendre le lien et les labels observés. « Mise en file » ne signifie pas que le worker a commencé ou terminé.
