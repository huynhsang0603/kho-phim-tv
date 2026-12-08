# -*- coding: utf-8 -*-
import sys
import urllib
import urllib2
import urlparse
import json
import ssl
import xbmc
import xbmcgui
import xbmcplugin

BASE_URL = sys.argv[0]
HANDLE = int(sys.argv[1])
ARGS = urlparse.parse_qs(sys.argv[2][1:])
WORKER_URL = "https://solitary-shape-d991.huynhsang0603.workers.dev"

def build_url(query):
    return BASE_URL + '?' + urllib.urlencode(query)

def fetch_json(url):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    req = urllib2.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    response = urllib2.urlopen(req, context=ctx, timeout=15)
    return json.loads(response.read().decode('utf-8'))

def list_catalogs():
    manifest = fetch_json(WORKER_URL + "/manifest.json")
    for cat in manifest.get("catalogs", []):
        cat_type = cat.get("type", "series")
        cat_id = cat.get("id", "")
        name = cat.get("name", cat_id).encode('utf-8')
        
        li = xbmcgui.ListItem(label=name)
        url = build_url({'mode': 'catalog', 'type': cat_type, 'id': cat_id, 'skip': 0})
        xbmcplugin.addDirectoryItem(handle=HANDLE, url=url, listitem=li, isFolder=True)
    xbmcplugin.endOfDirectory(HANDLE)

def list_movies(cat_type, cat_id, skip):
    skip = int(skip)
    if skip > 0:
        api_url = "{}/catalog/{}/{}/skip={}.json".format(WORKER_URL, cat_type, cat_id, skip)
    else:
        api_url = "{}/catalog/{}/{}.json".format(WORKER_URL, cat_type, cat_id)
        
    data = fetch_json(api_url)
    metas = data.get("metas", [])
    
    for item in metas:
        title = item.get("name", "No Title").encode('utf-8')
        item_id = item.get("id", "").encode('utf-8')
        item_type = item.get("type", cat_type)
        poster = item.get("poster", "")
        
        li = xbmcgui.ListItem(label=title)
        if poster:
            li.setArt({'thumb': poster, 'poster': poster})
        
        url = build_url({'mode': 'meta', 'type': item_type, 'id': item_id})
        xbmcplugin.addDirectoryItem(handle=HANDLE, url=url, listitem=li, isFolder=True)
        
    if len(metas) > 0:
        next_li = xbmcgui.ListItem(label="[COLOR yellow]Trang tiep theo >>[/COLOR]")
        next_url = build_url({'mode': 'catalog', 'type': cat_type, 'id': cat_id, 'skip': skip + len(metas)})
        xbmcplugin.addDirectoryItem(handle=HANDLE, url=next_url, listitem=next_li, isFolder=True)
        
    xbmcplugin.endOfDirectory(HANDLE)

def list_episodes(item_type, item_id):
    api_url = "{}/meta/{}/{}.json".format(WORKER_URL, item_type, urllib.quote(item_id))
    data = fetch_json(api_url)
    meta = data.get("meta", {})
    videos = meta.get("videos", [])
    poster = meta.get("poster", "")
    
    if not videos:
        li = xbmcgui.ListItem(label="Phat Phim (Full)")
        li.setProperty('IsPlayable', 'true')
        if poster:
            li.setArt({'thumb': poster, 'poster': poster})
        url = build_url({'mode': 'play', 'type': item_type, 'id': item_id})
        xbmcplugin.addDirectoryItem(handle=HANDLE, url=url, listitem=li, isFolder=False)
    else:
        for vid in videos:
            ep_title = vid.get("title", "Tap phim").encode('utf-8')
            vid_id = vid.get("id", item_id).encode('utf-8')
            li = xbmcgui.ListItem(label=ep_title)
            li.setProperty('IsPlayable', 'true')
            if poster:
                li.setArt({'thumb': poster, 'poster': poster})
            url = build_url({'mode': 'play', 'type': item_type, 'id': vid_id})
            xbmcplugin.addDirectoryItem(handle=HANDLE, url=url, listitem=li, isFolder=False)
            
    xbmcplugin.endOfDirectory(HANDLE)

def play_stream(item_type, vid_id):
    api_url = "{}/stream/{}/{}.json".format(WORKER_URL, item_type, urllib.quote(vid_id))
    data = fetch_json(api_url)
    streams = data.get("streams", [])
    
    if streams:
        stream_url = streams[0].get("url", "")
        play_item = xbmcgui.ListItem(path=stream_url)
        xbmcplugin.setResolvedUrl(HANDLE, True, listitem=play_item)
    else:
        xbmcgui.Dialog().notification("KKPhim", "Khong tim thay link phat!", xbmcgui.NOTIFICATION_ERROR)

mode = ARGS.get('mode', [None])[0]
if mode is None:
    list_catalogs()
elif mode == 'catalog':
    list_movies(ARGS['type'][0], ARGS['id'][0], ARGS.get('skip', [0])[0])
elif mode == 'meta':
    list_episodes(ARGS['type'][0], ARGS['id'][0])
elif mode == 'play':
    play_stream(ARGS['type'][0], ARGS['id'][0])
