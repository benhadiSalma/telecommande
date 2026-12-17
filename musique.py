"""Morceau en cours et commandes, via les contrôles multimédias de Windows."""
import asyncio, hashlib, threading
from datetime import datetime, timezone

try:
    from winrt.windows.media.control import (
        GlobalSystemMediaTransportControlsSessionManager as Gestionnaire,
        GlobalSystemMediaTransportControlsSessionPlaybackStatus as Etat)
    from winrt.windows.storage.streams import DataReader
    import winrt.windows.foundation.collections
except ImportError:
    raise SystemExit("Installe d'abord : py -m pip install winrt-runtime winrt-Windows.Foundation "
                     "winrt-Windows.Foundation.Collections winrt-Windows.Media.Control "
                     "winrt-Windows.Storage.Streams")

pochette = b""
_boucle = asyncio.new_event_loop()
threading.Thread(target=_boucle.run_forever, daemon=True).start()


def _lancer(tache):
    return asyncio.run_coroutine_threadsafe(tache, _boucle).result(timeout=5)


async def _session():
    """Apple Music en priorité, sinon le lecteur actif."""
    gestion = await Gestionnaire.request_async()
    for s in gestion.get_sessions():
        if "applemusic" in s.source_app_user_model_id.lower():
            return s
    return gestion.get_current_session()


async def _infos():
    global pochette
    s = await _session()
    if not s:
        return {}
    p = await s.try_get_media_properties_async()
    artiste, album = p.artist, p.album_title
    if not album and " — " in artiste:  # Apple Music réunit parfois « artiste — album »
        artiste, album = artiste.split(" — ", 1)

    image = b""
    if p.thumbnail:
        flux = await p.thumbnail.open_read_async()
        lecteur = DataReader(flux.get_input_stream_at(0))
        await lecteur.load_async(flux.size)
        tampon = bytearray(flux.size)
        lecteur.read_bytes(tampon)
        image = bytes(tampon)
    pochette = image

    lecture = s.get_playback_info().playback_status == Etat.PLAYING
    t = s.get_timeline_properties()
    position, duree = t.position.total_seconds(), t.end_time.total_seconds()
    if lecture and duree:  # Windows n'actualise la position que de temps en temps
        position += (datetime.now(timezone.utc) - t.last_updated_time).total_seconds()
    return {"titre": p.title, "artiste": artiste, "album": album, "lecture": lecture,
            "position": max(0, min(position, duree)), "duree": duree,
            "art": hashlib.md5(image).hexdigest() if image else ""}


async def _commande(cmd):
    s = await _session()
    actions = {"playpause": "try_toggle_play_pause_async",
               "suivant": "try_skip_next_async",
               "precedent": "try_skip_previous_async"}
    if not s or cmd not in actions:
        return False
    return await getattr(s, actions[cmd])()


def infos():
    try:
        return _lancer(_infos())
    except Exception as e:
        print("Lecture du morceau impossible :", e)
        return {}


def commande(cmd):
    try:
        return _lancer(_commande(cmd))
    except Exception:
        return False
