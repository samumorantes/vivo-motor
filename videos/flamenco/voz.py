"""free draft voice (edge-tts). ElevenLabs only after Samu's OK, one take"""
import asyncio,edge_tts,os
T={'h':'Si un flamenco comiera solo arándanos, ¿se volvería azul?','a':'Mira, los flamencos no son rosados.','b':'Nacen grises.','c':'Y los camarones que comen les dan ese color.','d':'Y tú...','e':'perdiste tu color cuando ella te dejó en visto, y subió una historia con otro.','z':'Envíale esto a tu amigo que anda sin color.'}
async def go():
    for k,t in T.items(): await edge_tts.Communicate(t,'es-ES-AlvaroNeural',rate='+14%').save(f'voz/{k}.mp3')
os.chdir(os.path.dirname(os.path.abspath(__file__))); asyncio.run(go())
