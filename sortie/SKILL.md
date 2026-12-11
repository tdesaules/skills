---
name: sortie
description: Préparer une issue GitHub exécutable par Sortie, ou confier un ticket existant au worker OpenCode. À utiliser pour cadrer, publier ou mettre en file une tâche Sortie ; pas pour implémenter la tâche ni pour administrer le service.
---

# Confier une tâche à Sortie

1. Identifier le dépôt et l’intention : **brouillon**, **création sur GitHub**
   ou **mise en file pour exécution**. Vérifier le dépôt et le label d’entrée
   dans la documentation ou le template de l’instance cible. Par exemple, dans
   `tdesaules/chez-moi`, `.chezmoidata/sortie.yaml` indique le dépôt et
   `dot_config/sortie/private_WORKFLOW.md.tmpl` définit ses états.
   Consulter les sources, jamais le workflow privé rendu qui contient le jeton.
   Ne pas promettre l’exécution sur un dépôt sans instance configurée.
2. Consulter `AGENTS.md`, les fichiers concernés et les issues ouvertes
   similaires (`gh issue list -R OWNER/REPO --state open --search "…"`).
   Si un numéro est fourni, lire l’issue et ses labels. Préférer compléter un
   ticket correspondant plutôt que créer un doublon. Ne pas remettre en file
   un ticket déjà en cours, en revue ou terminé sans demande explicite.
3. Rédiger dans la langue du demandeur. Titre : **verbe + résultat concret**.
   Le corps doit être autonome : le worker ne voit pas la conversation.
   Inclure uniquement ce qui aide à exécuter et vérifier la tâche :
   - **Objectif et contexte** : comportement actuel, résultat attendu, raison.
   - **Périmètre** : composants ou chemins vérifiés, contraintes, exclusions.
   - **Acceptation** : critères observables sous forme de cases à cocher.
   - **Vérification** : commande adaptée au dépôt ou scénario manuel et résultat
     attendu. Pour un bug, préciser la reproduction si elle est connue.
   Distinguer faits et hypothèses. Si une décision change le résultat attendu,
   poser une question ciblée avant la mise en file. Ne jamais copier de secrets.
4. Pour un brouillon, restituer titre et corps sans écriture distante. Pour
   créer une issue, utiliser `gh issue create -R OWNER/REPO --title … --body-file …`
   avec le Markdown en fichier ou sur stdin. Ne pas interpoler le texte du
   demandeur dans une commande shell. N'ajouter les labels thématiques que
   s'ils existent et décrivent effectivement la tâche.
5. **Uniquement si la tâche est déléguée pour exécution**, ajouter le label
   d’entrée (`sortie-ready` sur `tdesaules/chez-moi`). À la création, utiliser
   `--label LABEL_ENTREE` avec le corps complet ; sur une issue existante,
   finaliser le corps avant `gh issue edit NUM -R OWNER/REPO --add-label LABEL_ENTREE`.
   Ne pas appliquer les labels d’exécution, de revue ou de fin. Respecter les
   règles du dépôt : dans `tdesaules/chez-moi`, le worker remet un commit local
   à la revue, sans push ni PR.
6. Après une écriture, relire `gh issue view NUM -R OWNER/REPO --json url,title,labels,state`.
   Renvoyer le lien et distinguer **publiée sans déclenchement**, **mise en file**
   ou **déjà prise en charge** selon l’état observé.
