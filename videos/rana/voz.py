import asyncio,edge_tts,os
T={'h':'Si una rana se congela viva, ¿se muere?','a':'Mira, la rana de bosque pasa el invierno congelada.','b':'No respira.','c':'Y su corazón, se para.','d':'Así pasa meses, dura como una piedra.','e':'Llega la primavera, la rana se descongela,','f':'pero su corazón...','g':'como el tuyo,','i':'sigue congelado desde que ella se fue.','z':'Envíale esto a tu amigo, que sigue congelado por ella.'}
async def go():
    for k,t in T.items(): await edge_tts.Communicate(t,'es-ES-AlvaroNeural',rate='+14%').save(f'voz/{k}.mp3')
os.chdir(os.path.dirname(os.path.abspath(__file__))); asyncio.run(go())
