# Télécommande Apple Music

Contrôle la musique de ton PC Windows depuis ton téléphone, sur le même Wi-Fi.
Il faut Python 3.11 ou plus récent.

## Version avec recherche (recommandée)
Nécessite l'application Apple Music (Microsoft Store), en anglais.

    py -m pip install -r requirements.txt
    py apple-music-remote.py

Ouvre ensuite sur ton téléphone l'adresse affichée.
Pas de mot de passe : à utiliser seulement sur un Wi-Fi de confiance.

## Version simple (sans recherche)
Marche aussi avec Apple Music dans le navigateur.

    py -m pip install winrt-runtime winrt-Windows.Foundation winrt-Windows.Foundation.Collections winrt-Windows.Media.Control winrt-Windows.Storage.Streams
    py telecommande.py

## Crédits
`apple-music-remote.py` et `requirements.txt` viennent du projet
d'ahmetberber, sous licence MIT (voir `LICENSE`) :
https://github.com/ahmetberber/windows-apple-music-remote
