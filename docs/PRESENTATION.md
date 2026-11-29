# Présentation du projet — Incident Desk

## Présentation orale (3 à 5 minutes)

Bonjour, je présente **Incident Desk**, une application web de gestion de signalements réalisée pour le cours *Introduction à la sécurité des applications*. Elle intègre également mon CV comme page d’accueil publique.

Le projet fourni par le cours était un starter Django. J’ai conservé sa pile et ses contrôles existants au lieu de le réécrire dans une autre technologie. L’application utilise Django, ses templates, son ORM et une base PostgreSQL pour le déploiement; l’interface est responsive et utilise du CSS et du JavaScript natifs.

Le parcours public présente mon profil, mes formations, mon stage au CIAPOL, mes projets et mes certifications. Le site n’affiche pas mon âge ni mon numéro de téléphone. Les filtres de compétences, la navigation de section, les accordéons, le mode sombre et l’impression du CV sont disponibles au clavier.

La partie connectée permet à un utilisateur de créer et consulter ses propres incidents. Un administrateur peut consulter le registre global et supprimer un signalement après confirmation. Chaque incident reçoit son propriétaire depuis la session côté serveur; ce champ ne vient jamais du formulaire. Une tentative d’accès au détail d’un autre utilisateur est refusée.

Les principales protections sont l’authentification Django avec hachage de mots de passe, les cookies de session HttpOnly, la rotation de session, les formulaires POST protégés par CSRF, les requêtes ORM, l’échappement automatique des templates, les contrôles d’accès par rôle, une limitation des échecs de connexion et un journal d’audit. Les réponses privées ne sont pas mises en cache et une CSP limite les ressources au même site.

Les tests automatisés couvrent notamment la confidentialité des signalements, le rôle admin, la suppression, la validation des champs, les tentatives de connexion et la protection CSRF. Les workflows GitHub fournissent les contrôles de tests, CodeQL, dépendances et secrets; un scan ZAP est manuel et doit viser uniquement l’application dont je suis propriétaire.

Ce travail reste un prototype académique : il utilise exclusivement des données synthétiques. La configuration Vercel/PostgreSQL est préparée, mais un déploiement public et les résultats GitHub Actions ne sont à annoncer qu’après avoir créé les comptes, configuré les secrets et vérifié l’URL.

## Démonstration

1. Accueil : sections CV, filtrage des compétences, mode sombre et lien de contact.
2. Ouvrir le menu **Connexion** et se connecter avec le compte utilisateur de cours.
3. Créer un incident de test et le retrouver dans le registre.
4. Montrer que l’utilisateur ne voit que ses signalements.
5. Se connecter avec le compte administrateur, ouvrir **Administration**, consulter le journal, puis supprimer un incident synthétique.
6. Montrer les tests Django et les workflows CI/SAST/SCA.

## Architecture

```mermaid
flowchart LR
  Visitor[Navigateur public] --> CV[CV public Django]
  User[Utilisateur connecté] --> Web[Pages Django]
  Admin[Administrateur] --> Web
  Web --> Access[Authentification, CSRF, rôles, propriété]
  Access --> ORM[Django ORM]
  ORM --> DB[(PostgreSQL)]
  Access --> Audit[Journal d'audit et tentatives]
  CI[GitHub Actions] --> Tests[Tests, CodeQL, audit dépendances, secrets]
  CI --> DAST[ZAP manuel sur URL autorisée]
  Web --> Hosting[Vercel]
```

## Démonstrations de sécurité à faire

- Utilisateur A connecté : l’incident de l’utilisateur B retourne 404.
- Utilisateur normal : POST de suppression refusé par le contrôle serveur (403).
- Administrateur : suppression permise après confirmation et enregistrée dans le journal.
- Sixième tentative de connexion échouée pour le même couple identifiant/adresse IP dans la fenêtre de 15 minutes : HTTP 429.
- Une chaîne ressemblant à une balise HTML est rendue comme texte, pas exécutée.
- Aucun secret, mot de passe ou jeton ne doit apparaître dans Git, les captures ou le journal.

Les comptes du cours sont créés par `seed_course_accounts` en demandant leurs mots de passe dans le terminal sans écho. Ne pas inscrire les secrets dans le rapport ou le dépôt.
