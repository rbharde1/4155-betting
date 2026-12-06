'use client';
import {Dialog,DialogContent,DialogHeader,DialogTitle,DialogDescription} from '@/components/ui/dialog';
import {Button} from '@/components/ui/button';
import {type Game} from '@/lib/basketball';
import {selectionQuote,type Selection} from '@/lib/slip';
import {americanOdds,combinedDecimal} from '@/lib/parlay';
import ModelProps from './model-props';
export default function GameProps({game,mode,ready,busy,onClose,legs,onSelect}:{game:Game;mode:string;ready:boolean;busy:boolean;onClose:()=>void;legs:Selection[];onSelect:(s:Selection)=>void}){
 const odds=legs.length?americanOdds(combinedDecimal(legs.map(leg=>selectionQuote(leg).odds))):null;
 const oddsLabel=odds===null?'':` · ${legs.length===1?'Odds':'Combined odds'} ${odds>0?'+':''}${odds}`;
 return <Dialog open onOpenChange={open=>{if(!open&&!busy)onClose()}}><DialogContent className="player-props-dialog" showCloseButton={!busy}><DialogHeader><div className="eyebrow">PLAYER PROPS · PAPER ONLY</div><DialogTitle>{game.awayCode} at {game.homeCode}</DialogTitle><DialogDescription>{game.away} vs. {game.home} · {game.time} ET</DialogDescription></DialogHeader>
 <Button type="button" disabled={busy} onClick={onClose}>Review pick slip · {legs.length} {legs.length===1?'pick':'picks'}{oddsLabel}</Button>
 {!ready&&<p role="status">You can build a pick slip while your weekly balance is unavailable. Your balance must load before you can submit.</p>}
 <ModelProps game={game} mode={mode} busy={busy} legs={legs} onSelect={onSelect}/>
 </DialogContent></Dialog>
}
