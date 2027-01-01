"""
Common words that say little about what a text is about.

The lists were written for this package and checked in January 2027 against two published ones:

- English: the NLTK stopwords corpus, https://github.com/nltk/nltk_data. Every whole word in
  it is in ENGLISH or NEGATIONS. Pieces of contractions, such as "didn", are not needed here.
- Filipino: stopwords-iso, https://github.com/stopwords-iso/stopwords-tl. Its grammatical
  words are in FILIPINO or NEGATIONS. The most frequent words of Tagalog film subtitles
  (https://github.com/hermitdave/FrequencyWords) and of 300 random Tagalog Wikipedia pages were
  then read through for words that were missing.

Where they differ, these rules decide:

1. Leave out words that only have a grammatical role, such as "the", "ng" and "po".
2. Include the spellings of chats and Taglish, such as "nmn" and "lng". The published Filipino
   list has none of them.
3. Keep words that can be the point of a text. The published Filipino list leaves out "gusto"
   (like), "kulang" (lacking), "mahusay" (excellent), "marami" (many) and numbers, for example.
4. Keep words with two meanings if one of them matters, such as "bago" (before, or new),
   "kita" (you, or income) and "man", which is a particle in Filipino.
5. Include the forms with a linker, such as "akong" for "ako" and "bang" for "ba", unless the
   form is a common English word, such as "ring" and "hang".

To improve a list, add lower case words separated by spaces, and follow these rules.
"""

ENGLISH = set("""
a about above after again against all also am an and any are as at be because been before being
below between both but by came can come could did do does doing done down during each either else
etc even ever every few for from further get gets getting go goes going gone got had has have
having he her here hers herself him himself his how i if im in into is it its itself ive just
let lot made make makes many may me might more most much must my myself now of off on once one only
or other our ours ourselves out over own per really same she should since so some still such than
that the their theirs them themselves then there these they thing things this those through to too
under until up upon us very was we well went were what when where whether which while who whom
whose why will with within would yet you your yours yourself yourselves youre
i'm i've i'd i'll you're you've you'd you'll we're we've we'd we'll they're they've they'd
they'll he'd he'll she'd she'll it'd it'll that'll there'd who'd who'll would've could've should've
""".split())

FILIPINO = set("""
aba abang ah akin aking ako akong alin aling alinman amin aming ang ano anong anu anuman anumang at
atin ating ay ayan ayon ayun ba bagaman bakit bang basta bawat dahil dapat daw diba din ding dito
ditong diyan doon doong dto dun dyan e eh eto etong gaano gaanong ganito ganitong ganon ganong
ganoon ganoong ganun ganung ganyan ganyang gayon gayundin gayunman ha habang hanggang heto hetong
hoy huy ikaw ilan ilang inyo inyong isang ito itong iyan iyang iyo iyon iyong ka kahit kailan
kailanman kami kaming kang kanila kanilang kanino kaninong kaniya kaniyang kanya kanyang kapag kasi
kasing katulad kay kaya kayang kayo kayong kaysa kc kelan kesa kina kng ko kong kse ksi kundi kung
lahat lamang lang lng maaari maaaring maari maaring maging mas masyado masyadong may mayroon
mayroong medyo meron merong mga mismo mismong mo mong mula muna munang na nag naging nalang naman
namang namin naming nandito nang napaka narito nasa nasaan natin nating ng nga ngang ngayon ngayong
ngunit ni nila nilang nina ninyo ninyong nito nitong niya niyan niyang niyo niyon niyong nlang nlng
nmn noon noong nun nung nya nyan nyang nyo nyong o oh oo opo pa paano paanong pag pagkatapos pala
palang pamamagitan pang para parang pati pero pinaka po pong pra puwede puwedeng pwede pwedeng raw
rin rito ritong roon sa saan saang saanman sakanya saken sakin saking samantala samantalang samin
sapagkat sayo sayong si sila silang sina sino sinong sinuman sinumang siya siyang sobrang subalit
sya syang talaga talagang tapos tayo tayong tulad tungkol uh ung upang yan yang yata yatang yon yong
yun yung
""".split())

# Left out on their own, but kept in phrases, where they turn the meaning around
NEGATIONS = set("""
no nor not never cannot can't cant don't dont doesn't doesnt didn't didnt isn't isnt wasn't wasnt
aren't arent weren't werent won't wont wouldn't wouldnt shouldn't shouldnt couldn't couldnt haven't
havent hasn't hasnt hadn't hadnt mightn't mustn't needn't shan't hindi hinde di wala walang huwag wag
""".split())
