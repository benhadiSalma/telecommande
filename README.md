# Télécommande Apple Music

Contrôle la musique de ton PC Windows depuis ton téléphone, sur le même Wi-Fi,
avec une icône d'app sur l'écran d'accueil. Aucune commande à taper.

## Installation (une seule fois)

1. Sur le PC, double-clique sur **Installer.bat**.
   - Si Python manque, il s'installe tout seul : relance alors Installer.bat.
   - Windows demande une autorisation pour le pare-feu : clique sur **Oui**.
2. Une page avec un **QR code** s'ouvre sur le PC. Scanne-le avec le téléphone.
3. Ajoute la page à l'écran d'accueil :
   - **iPhone** : dans Safari, bouton **Partager** puis **« Sur l'écran d'accueil »**.
   - **Android** : dans Chrome, menu ⋮ puis **« Ajouter à l'écran d'accueil »**.

Ensuite, il suffit de toucher l'icône **Télécommande** sur le téléphone.
La télécommande démarre toute seule à chaque allumage du PC, sans fenêtre.

## Bon à savoir

- Il faut l'application Apple Music (Microsoft Store). La recherche marche
  avec l'interface d'Apple Music en anglais.
- Pas de mot de passe : à utiliser seulement sur un Wi-Fi de confiance.
- Si l'icône ne marche plus un jour, l'adresse du PC a sans doute changé :
  relance Installer.bat et rescanne le QR code. Pour éviter ça, réserve une
  adresse IP fixe pour le PC dans les réglages de ta box.
- Pour tout enlever : double-clique sur **Desinstaller.bat**.
- Revoir le QR code à tout moment : http://localhost:8765/connecter sur le PC.

## Version simple (sans recherche)
Marche aussi avec Apple Music dans le navigateur.

    py -m pip install winrt-runtime winrt-Windows.Foundation winrt-Windows.Foundation.Collections winrt-Windows.Media.Control winrt-Windows.Storage.Streams
    py telecommande.py

## Crédits
`apple-music-remote.py` et `requirements.txt` viennent du projet
d'ahmetberber, sous licence MIT (voir `LICENSE`) :
https://github.com/ahmetberber/windows-apple-music-remote
