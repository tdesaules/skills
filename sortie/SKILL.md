---
name: sortie
description: À utiliser pour « crée une issue Sortie GitHub pour… » et les demandes équivalentes de création d’un nouveau ticket prêt pour Sortie. Ne couvre pas les brouillons, la remise en file de tickets existants ni la réalisation du travail.
---

# Créer une issue Sortie GitHub

La demande autorise la création d’une issue avec le label qui déclenche le worker. Le ticket doit être exécutable sans accès à la conversation.

## Identifier la cible

- Identifier le dépôt, ses instructions et l’instance qui le surveille. Lire sa documentation ou son template source, jamais le workflow privé rendu avec ses secrets.
- Vérifier le label d’entrée et les éventuels filtres de sélection. Dans `tdesaules/chez-moi`, voir `.chezmoidata/sortie.yaml` et `dot_config/sortie/private_WORKFLOW.md.tmpl`. Ne pas transposer les labels à un autre dépôt.
- Chercher un doublon avec `gh issue list -R OWNER/REPO --state open --search "…"`. Si le travail est déjà suivi, rendre le lien sans modifier ni relancer le ticket.
- Si plusieurs résultats incompatibles sont possibles, demander lequel est attendu. Sinon, rédiger directement.

## Rédiger le corps

Titre : **verbe + résultat concret**, dans la langue du demandeur. Utiliser les trois rubriques ci-dessous pour chaque issue (traduire les titres si nécessaire). Remplacer les indications par les faits propres à la tâche.

```markdown
## Contexte
Où se situe le besoin et que se passe-t-il aujourd’hui ? Pour un bug, donner la reproduction connue.

## Résultat attendu
Décrire le changement observable. Mentionner uniquement les contraintes qui changent la solution.

## Vérification
Indiquer une commande ou une action manuelle, puis le résultat qui permettra de constater le succès.
```

Ajouter un chemin vérifié, un exemple ou un lien si cela évite une ambiguïté. Ne pas inventer de commande, imposer un plan technique inutile ni annoncer un test comme déjà réussi. Les consignes permanentes (commit, revue, push) restent dans le workflow du dépôt.

## Connaître le cycle de développement

Ce cycle décrit la cible **si l’instance autorise les PR**. Il sert à orienter le demandeur, pas à ajouter une quatrième rubrique à l’issue. Vérifier le workflow en vigueur : une instance « commit local » ne publie rien. Créer le ticket n’autorise pas l’agent de saisie à pousser, ouvrir une PR ou fusionner.

1. **Démarrage.** L’issue reçoit le label d’entrée. Sortie la prend en charge et la passe en cours. Le worker travaille sur `sortie/<numéro>` ; dès le premier commit publié, l’identité de publication ouvre une seule PR **draft** vers `main`, liée à l’issue (`Closes #<numéro>`). Un lien sur l’issue permet de suivre le diff.
2. **Pendant le travail.** Les commits suivants alimentent la même PR. Pour préciser le besoin, commenter **l’issue** : avec le flux de commentaires actif, les messages d’auteurs autorisés sont remis au début du prochain tour, sans interrompre celui en cours.
3. **Remise.** Après les vérifications, le worker résume dans la PR les changements, les tests réellement exécutés et les limites. La PR passe à **Ready for review** et l’issue en revue. Les labels de l’issue pilotent Sortie ; un label sur la PR ne remplace pas son état GitHub.
4. **Corrections.** Sur une PR suivie (`.sortie/scm.json`) avec `reactions.review_comments` activée, soumettre les remarques de ligne via **Request changes**. Sortie transmet les remarques de cette revue pour un tour de correction ; le worker teste et pousse sur la même branche. Un commentaire libre dans la conversation de la PR, une revue en attente ou soumise comme **Comment** ne déclenche pas ce tour. Ne pas promettre que l’agent a lu ces messages.
5. **Décision finale.** Le relecteur décide de fusionner ou de demander d’autres corrections. Une fusion vers la branche par défaut clôt l’issue liée par `Closes`. Pour demander formellement des changements sur GitHub, le relecteur doit être distinct de l’auteur de la PR.

## Publier et vérifier

Vérifier les labels existants (`gh label list -R OWNER/REPO`). Appliquer le label d’entrée dès la création, par exemple `sortie-ready` sur `tdesaules/chez-moi`. Ajouter un label thématique uniquement s’il existe et s’applique. Ne pas créer de labels ni attribuer `sortie-in-progress`, `sortie-review` ou `sortie-done` à la création.

Utiliser `gh issue create -R "$repo" --title "$titre" --body-file "$fichier" --label "$entree"` avec le Markdown en fichier ou sur stdin. Ne pas interpoler le contenu dans une commande shell. Relire l’issue via `gh issue view URL --json url,title,labels,state`, puis rendre le lien et les labels observés. « Mise en file » ne signifie pas que le worker a commencé ou terminé.
