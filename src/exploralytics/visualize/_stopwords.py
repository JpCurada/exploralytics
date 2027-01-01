"""
Common words that say little about what a text is about.

The lists were written for this package and checked in January 2027 against two published ones:

- English: the NLTK stopwords corpus, https://github.com/nltk/nltk_data. Every whole word in
  it is in ENGLISH or NEGATIONS. Pieces of contractions, such as "didn", are not needed here.
- Filipino: stopwords-iso, https://github.com/stopwords-iso/stopwords-tl. Its grammatical
  words are in FILIPINO or NEGATIONS.

Where they differ, these rules decide:

1. Leave out words that only have a grammatical role, such as "the", "ng" and "po".
2. Include the spellings of chats and Taglish, such as "nmn" and "lng". The published Filipino
   list has none of them.
3. Keep words that can be the point of a text. The published Filipino list leaves out "gusto"
   (like), "kulang" (lacking), "mahusay" (excellent), "marami" (many) and numbers, for example.
4. Keep words with two meanings if one of them matters, such as "bago" (before, or new) and
   "man", which is a particle in Filipino.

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
aba akin aking ako alin amin aming ang ano anong anu anumang at atin ating ay ayan ayon ba bakit basta
bawat daw dahil dapat din dito diyan dyan doon dun e eh eto ganito ganoon ganun ganyan gayon gayunman ha
habang hanggang heto ikaw inyo inyong ito itong iyan iyo iyon iyong isang kahit kailanman kami kanila
kanilang kanino kaniya kaniyang kanya kanyang kapag kasi katulad kay kaya kayo kaysa ka ko kong kung kundi lamang
lang lng lahat maaari maaaring maging mas may mayroon meron mga mismo mo mula muna na nag naging nang napaka naman nmn namin naming
nandito narito nasa nasaan natin nating ng nga ngayon ngunit ni nila nilang nina ninyo nito niya niyang nya niyan niyo nyo niyon
nung noon noong nun nya o oo opo pa paano pag pagkatapos pala pamamagitan para pati pero po raw rin rito roon sa
saan si sila silang sina sino siya sya sobrang subalit tayo talaga tapos tulad tungkol una ung upang
ung yan yang yata yon yong yun yung kc ksi kse pra pro
""".split())

# Left out on their own, but kept in phrases, where they turn the meaning around
NEGATIONS = set("""
no nor not never cannot can't cant don't dont doesn't doesnt didn't didnt isn't isnt wasn't wasnt
aren't arent weren't werent won't wont wouldn't wouldnt shouldn't shouldnt couldn't couldnt haven't
havent hasn't hasnt hadn't hadnt mightn't mustn't needn't shan't hindi hinde di wala walang huwag wag
""".split())
