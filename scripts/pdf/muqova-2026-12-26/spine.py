import art
from playwright.sync_api import sync_playwright
SB={'A':{1:art.INK,2:art.RED,3:art.CREAM,4:art.CEM},'B':art.BB,'C':{i:art.CC[i][1] for i in(1,2,3,4)},'D':{i:art.DB[i][0] for i in(1,2,3,4)}}
if __name__=='__main__':
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'); g=b.new_page(viewport=dict(width=1680,height=84))
        for n in SB:
            for i,bg in SB[n].items():
                fg='#fff' if bg in(art.INK,art.RED) else art.INK; ac='#fff' if bg==art.RED else art.RED
                g.set_content(f"<style>{art.FONT}body{{margin:0;background:{bg};color:{fg};font:600 36px/84px Onest;letter-spacing:-.01em}}div{{position:absolute;top:0}}</style><div style='left:70px'>{art.T[i][0].replace('<br>',' ')}</div><div style='right:70px;top:22px;line-height:0'>{art.logo(136,fg,ac,False)}</div>"); g.wait_for_timeout(120); g.screenshot(path=f'art/{n}s{i}.png')
