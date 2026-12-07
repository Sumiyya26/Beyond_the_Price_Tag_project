# Speaker scripts and notes (final): every part in English (EN) and professional Roman Urdu (UR).
# Presenters can use whichever version they are comfortable with.
# [CLICK] = press the clicker / right arrow once.
# Order: Haris (1-2) -> Abdullah (3-6) -> Summiya (7-9) -> Haris (10-14).


def S(*parts):
    """Build a script. Each part is either a stage direction "(...)" or a tuple (click_before, en, ur)."""
    out = []
    for p in parts:
        if isinstance(p, str):
            out.append(p)
            continue
        click, en, ur = p
        if click:
            out.append("[CLICK]")
        out.append("EN: " + en)
        out.append("UR: " + ur)
        out.append("")
    return "\n".join(out)


def B(en, ur):
    """Bilingual note: English line followed by Urdu line."""
    return en + "\nUR: " + ur


SLIDES_TEXT = [
    # 1 HOOK
    dict(
        speaker="Muhammad Haris", time="0:50",
        script=S(
            "(Let the slide sit for 2–3 seconds. Do not introduce yourself yet.)",
            (False,
             "Assalam-o-Alaikum, everyone. Before we introduce ourselves, a quick question. Imagine a daily-wage labourer in Multan. He works one full day. How many kilos of atta can that day's pay buy? Just call out a number.",
             "Assalam-o-Alaikum. Apna taaruf karwane se pehle aap se ek mukhtasar sawal. Farz kijiye Multan mein ek dihari-daar mazdoor hai jo poora din kaam karta hai. Us ek din ki ujrat se kitne kilo atta khareeda ja sakta hai? Aap koi bhi andaza batayein."),
            "(Take two or three guesses.)",
            (True, "In 2020, his 700 rupees bought about 17 kilos.",
             "2020 mein us ki 700 rupay ki dihari se taqreeban 17 kilo atta aata tha."),
            (True, "In April 2023, he earned a little more, 816 rupees, but atta had gone from 40 to 130 rupees a kilo. A full day's work bought just 6 kilos.",
             "April 2023 mein us ki dihari barh kar 816 rupay ho gayi, lekin atte ki qeemat 40 se 130 rupay fi kilo tak pohanch gayi. Poore din ki mehnat se sirf 6 kilo atta."),
            (True, "And this August, the latest data: 8.7 kilos, and falling again.",
             "Aur is saal August ke taaza tareen data ke mutabiq 8.7 kilo, aur yeh miqdaar dobara kam ho rahi hai."),
            (True, "Same work. Same hours. One-third of the food. That is what our project is about.",
             "Wohi kaam, wohi auqaat-e-kaar, magar khoraak sirf ek-tihaai. Hamara project isi masle ke baare mein hai."),
        ),
        engage=B("Ask the class to call out guesses before the first click. Any answer works.",
                 "Pehle click se pehle class se andaza poochein. Koi bhi jawab theek hai."),
        points=[B("Real numbers: Multan daily wage ÷ price of 1 kg of atta (WFP / PBS data).",
                  "Asli adaad: Multan ki dihari ÷ ek kilo atte ki qeemat (WFP / PBS data).")],
    ),
    # 2 TITLE
    dict(
        speaker="Muhammad Haris", time="0:15",
        script=S(
            (False,
             "Our project is called 'Beyond the Price Tag', for Dr. Hayyat's Statistical Learning course. I'm Muhammad Haris, and with me are Abdullah Salfi and Summiya. Abdullah will start with the problem.",
             "Hamare project ka unwaan hai 'Beyond the Price Tag', jo Dr. Hayyat ke Statistical Learning course ke liye tayyar kiya gaya hai. Main Muhammad Haris hoon, aur mere saath Abdullah Salfi aur Summiya hain. Abdullah masle ka taaruf karwayenge."),
        ),
        points=[B("Keep this short. The hook has already done the work.",
                  "Isay mukhtasar rakhein; pehli slide apna kaam kar chuki hai.")],
    ),
    # 3 PROBLEM
    dict(
        speaker="Abdullah Salfi", time="0:45",
        script=S(
            (False,
             "Thank you, Haris. Since 2015, the daily wage has risen 151 percent. That's the teal bar. Every bar above it is a food that rose faster: rice 244 percent, ghee 230, wheat 220.",
             "Shukriya, Haris. 2015 se ab tak dihari mein 151 feesad izafa hua hai; yeh teal rang ka bar hai. Is se upar har bar aisi khurak hai jo is se zyada tezi se mehngi hui: chawal 244 feesad, ghee 230 aur gandum 220 feesad."),
            (True,
             "And it didn't happen slowly. It came in shocks: COVID in 2020, floods and a 60 percent diesel jump in a single month in 2022, the atta crisis in 2023, and atta is rising again in 2026.",
             "Aur yeh izafa aahista aahista nahi hua, balke jhatkon ki soorat mein aaya: 2020 mein COVID, 2022 mein selaab aur sirf ek mahine mein diesel ki qeemat mein 60 feesad izafa, 2023 mein atte ka bohran, aur 2026 mein atta ek baar phir mehnga ho raha hai."),
            (True,
             "Price reports tell us what has already happened. Nobody tells decision-makers what is likely to happen next month. That is the gap we tried to fill with machine learning.",
             "Qeematon ki reports humein sirf yeh batati hain ke kya ho chuka hai. Faisla saaz idaron ko koi yeh nahi batata ke agle mahine kya hone wala hai. Isi khala ko hum ne machine learning ke zariye pur karne ki koshish ki."),
        ),
        points=[B("Bars: 2015 average price vs the last 12 months (5-city average).",
                  "Bars: 2015 ki ausat qeemat ka muqabla pichle 12 mahinon se (5 shehron ki ausat)."),
                B("Diesel: Rs 145 in May 2022 → Rs 231 in June 2022 (+60%).",
                  "Diesel: May 2022 mein Rs 145, June 2022 mein Rs 231 (+60%).")],
    ),
    # 4 PIPELINE
    dict(
        speaker="Abdullah Salfi", time="0:40",
        script=S(
            (False,
             "To do this, we built a pipeline of seven simple steps. First, we cleaned the data. Second, we explored it and turned the patterns into clues for the model. Third, we grouped similar foods. Fourth, our models predicted next month's price. Then we added a range around each forecast, an early warning for big jumps, and finally an explanation of why the model made each prediction.",
             "Is maqsad ke liye hum ne saat aasaan marahil par mushtamil ek pipeline banayi. Pehle data ko saaf kiya. Phir data ka jaiza le kar patterns talash kiye aur unhein model ke liye ishaaron mein badla. Teesre marhale mein milti-julti ashya ko groups mein taqseem kiya. Chauthe marhale mein models ne agle mahine ki qeemat ki peshgoi ki. Phir har forecast ke saath ek range, bare izafe ki pehle se warning, aur aakhir mein yeh wazahat shamil ki ke model ne har peshgoi kyun ki."),
            (True,
             "Together, these steps answer four simple questions: which foods are most unstable, do foods form natural groups, can machine learning beat a simple guess, and can we trust the result?",
             "Yeh tamam marahil chaar sawalon ka jawab dete hain: kaun si ashya ki qeemat sab se zyada ghair mustehkam hai, kya ashya ke qudrati groups bante hain, kya machine learning ek saada andaze ko maat de sakti hai, aur kya hum is natije par aitmaad kar sakte hain?"),
        ),
        points=[B("Just point to each step. The details come in the next slides.",
                  "Har marhale ki taraf sirf ishaara karein; tafseel agli slides mein hai.")],
    ),
    # 5 DATA
    dict(
        speaker="Abdullah Salfi", time="0:50",
        script=S(
            (False,
             "Where does the data come from? The Pakistan Bureau of Statistics collects these prices, and the UN World Food Programme publishes them openly. We have 22 years of monthly prices for 13 foods in 5 cities, which gives 62 price series.",
             "Yeh data kahan se aaya? Pakistan Bureau of Statistics yeh qeematein jama karta hai aur Aqwam-e-Muttahida ka World Food Programme inhein awami taur par shaya karta hai. Hamare paas 5 shehron mein 13 ashya ki 22 saal ki mahana qeematein hain, yaani kul 62 price series."),
            (False,
             "We followed three rules. One: only official data, no random internet datasets. Two: all rules were fixed before modelling, so we could not pick data that makes the model look good. Three: no fake values. Where a price was missing, we left it missing.",
             "Hum ne teen usool apnaye. Awwal: sirf sarkari data, internet ka koi ghair mustanad dataset nahi. Doem: tamam qawaid modelling se pehle tay kar liye gaye, taa ke hum aisa data muntakhib na kar sakein jo model ko behtar dikhaye. Soem: koi farzi qeemat shamil nahi ki gayi; jahan qeemat maujood nahi thi, use khali chhora gaya."),
            (True,
             "This chart shows the result. Each row is one food in one city, and each column is a month. Green means a real price that we kept. Orange means too many gaps, so we removed it.",
             "Yeh chart is ka natija dikhata hai. Har line ek shehar mein ek khurak ko zahir karti hai aur har column ek mahina hai. Sabz rang asli qeemat hai jo hum ne istemal ki; naranji rang ka matlab hai ke data mein bohat khala tha, is liye use nikaal diya gaya."),
        ),
        points=[B("Only 5 cities have prices in the file, so we used 5 cities.",
                  "File mein sirf 5 shehron ki qeematein thin, is liye 5 shehar istemal kiye."),
                B("Only 3.1% of the data was missing (96.9% present).",
                  "Sirf 3.1 feesad data ghair maujood tha (96.9 feesad maujood).")],
    ),
    # 6 EDA
    dict(
        speaker="Abdullah Salfi", time="1:00",
        script=S(
            (False,
             "A quick poll: which price swings the most from month to month: atta, milk or chicken? Hands up.",
             "Ek mukhtasar raaye: har mahine kis cheez ki qeemat sab se zyada upar-neeche hoti hai: atta, doodh ya chicken? Haath bulund kijiye."),
            (True,
             "The answer is chicken. In this chart, the darker the colour, the more the price swings. We call this volatility.",
             "Sahi jawab chicken hai. Is chart mein rang jitna gehra hai, qeemat utni hi zyada upar-neeche hoti hai. Isay volatility kehte hain."),
            (True,
             "Read down the rows and the foods differ by about seven times, from milk at 2 to chicken at 15. Read across the columns, the cities, and there is almost no difference. So what you buy matters far more than where you live.",
             "Rows ko upar se neeche dekhein to mukhtalif ashya mein taqreeban saat guna farq hai: doodh 2 aur chicken 15. Lekin columns, yaani shehron ke darmiyan, farq na hone ke barabar hai. Is ka matlab hai ke aap kya khareedte hain, yeh is se kahin zyada aham hai ke aap kahan rehte hain."),
            (True,
             "We used these patterns to design clues for the model. Jumps of more than 10 percent became the label for our warning model, the season became a clue, and diesel prices became a clue too. Summiya will continue from here.",
             "In patterns ki buniyad par hum ne model ke liye ishaare banaye. 10 feesad se zyada izafa hamare warning model ka label bana, mausam ek ishaara bana, aur diesel ki qeemat bhi ek ishaara bani. Ab Summiya guftagu aage barhayengi."),
        ),
        engage=B("Ask for a show of hands for atta, milk and chicken before the first click.",
                 "Pehle click se pehle atta, doodh aur chicken ke liye haath bulund karwayein."),
        points=[B("Volatility = how much a price moves up and down each month.",
                  "Volatility = har mahine qeemat kitni upar-neeche hoti hai."),
                B("Crisis years had 2–3 times more big jumps.",
                  "Bohran ke saalon mein bare izafe 2 se 3 guna zyada thay.")],
    ),
    # 7 GROUPS
    dict(
        speaker="Summiya", time="1:05",
        script=S(
            (False,
             "Thank you, Abdullah. We asked a simple question: do foods have price personalities? For each food in each city, we measured 9 traits, such as how much the price swings, how often it jumps, and how long it stays the same. PCA compressed these 9 traits into 3, and K-means then put similar foods into the same group. This is unsupervised learning: we gave no labels, and the algorithm found the groups on its own.",
             "Shukriya, Abdullah. Hum ne ek saada sawal kiya: kya mukhtalif ashya ki qeematon ki koi 'shakhsiyat' hoti hai? Har shehar mein har khurak ke liye hum ne 9 khusoosiyat napin, maslan qeemat kitni upar-neeche hoti hai, kitni baar achanak barhti hai aur kitni der tak yaksaan rehti hai. PCA ne in 9 khusoosiyat ko 3 mein samet diya, aur K-means ne milti-julti ashya ko ek group mein rakh diya. Isay unsupervised learning kehte hain: hum ne koi label nahi diya, algorithm ne khud groups talash kiye."),
            (True,
             "In this chart, each dot is one food in one city. The further right a dot is, the less stable that price is. Eggs and chicken sit far to the right.",
             "Is chart mein har nuqta ek shehar mein ek khurak hai. Jo nuqta jitna right par hai, us ki qeemat utni hi kam mustehkam hai. Ande aur chicken bohat right par hain."),
            (True,
             "Three groups appeared: fast-changing foods, eggs and chicken; crisis-hit staples, atta, sugar and daal; and sticky foods like ghee, milk and rice, whose price does not change in almost half of all months. We repeated the test 200 times and got the same groups every time.",
             "Teen groups saamne aaye: tezi se badalne wali ashya, yaani ande aur chicken; bohran se mutasir hone wali bunyadi ashya, yaani atta, cheeni aur daal; aur 'jami hui' ashya jaise ghee, doodh aur chawal, jin ki qeemat taqreeban aadhe mahinon mein bilkul nahi badalti. Hum ne yeh test 200 martaba dohraya aur har baar yehi groups bane."),
            (True,
             "The most interesting finding: during the crisis, atta, sugar and daal rose the fastest, 3.5 percent every month. That is faster than chicken.",
             "Sab se dilchasp baat yeh hai ke bohran ke dauran atta, cheeni aur daal sab se tezi se mehnge hue, har mahine 3.5 feesad. Yeh chicken se bhi zyada tez raftar thi."),
        ),
        points=[B("PCA = compressing many measurements into a few, while keeping most of the information (89%).",
                  "PCA = bohat si pemaishon ko kam pemaishon mein samet dena, aur zyada tar maloomat (89 feesad) mehfooz rakhna."),
                B("K-means = putting similar items into the same group.",
                  "K-means = milti-julti cheezon ko ek group mein rakhna."),
                B("Silhouette score 0.64 = the groups are clearly separated.",
                  "Silhouette score 0.64 = groups wazeh taur par alag hain.")],
    ),
    # 8 HOW WE FORECAST
    dict(
        speaker="Summiya", time="1:00",
        script=S(
            (False,
             "Now, forecasting. We predict the percentage change, not the price itself. Why? Tree models cannot predict a number they have never seen in training, and atta doubled in a single year. So we predict the change and convert it back into rupees.",
             "Ab forecasting ki taraf aate hain. Hum qeemat ki bajaye qeemat mein feesad tabdeeli ki peshgoi karte hain. Wajah yeh hai ke tree models aisa adad predict nahi kar sakte jo unhon ne training mein kabhi dekha hi na ho, aur atte ki qeemat ek hi saal mein dugni ho gayi thi. Is liye hum tabdeeli predict karte hain aur phir use rupay mein badal dete hain."),
            (False,
             "We gave the model 36 clues: recent changes, the trend, the season, what the same food did across Pakistan, and diesel and petrol prices. We compared four models: a simple guess, which says next month's price equals this month's, then Elastic Net, Random Forest and XGBoost.",
             "Hum ne model ko 36 ishaare diye: haaliya tabdeeliyan, rujhaan, mausam, poore Pakistan mein usi khurak ka haal, aur diesel aur petrol ki qeematein. Hum ne chaar models ka muqabla kiya: ek saada andaza, yaani agle mahine bhi yehi qeemat, phir Elastic Net, Random Forest aur XGBoost."),
            (True,
             "The most important rule: the model must never see the future. It learned from 2014 to 2019, we checked its settings on 2020–21, and the final test was 2022 to 2026.",
             "Sab se aham usool yeh tha ke model ko kabhi mustaqbil ka data na dikhaya jaye. Model ne 2014 se 2019 tak ke data se seekha, 2020–21 par us ki settings jaanchi gayin, aur aakhri imtehan 2022 se 2026 tak ke data par hua."),
            (True,
             "During the test, we retrained the model every month, exactly as it would work in real life. That gave 3,469 real forecasts.",
             "Test ke dauran hum ne har mahine model ko dobara train kiya, bilkul usi tarah jaise asal zindagi mein hota. Is tarah kul 3,469 haqeeqi forecasts haasil hue."),
        ),
        points=[B("If future data leaks into training, results look better than they really are. This is called data leakage.",
                  "Agar mustaqbil ka data training mein shamil ho jaye to natije asal se behtar nazar aate hain. Isay data leakage kehte hain."),
                B("Why not deep learning (LSTM)? The dataset is small (~9,000 rows); tree models usually do better at this size.",
                  "Deep learning (LSTM) kyun nahi? Data chhota hai (taqreeban 9,000 rows); is size par tree models aam taur par behtar hote hain.")],
    ),
    # 9 PLOT TWIST
    dict(
        speaker="Summiya", time="0:55",
        script=S(
            (False,
             "Hands up: who thinks XGBoost easily beats the simple guess?",
             "Haath bulund kijiye: kis ka khayal hai ke XGBoost aasani se saade andaze ko maat de dega?"),
            (True,
             "It did not. Elastic Net and XGBoost were slightly worse than the simple guess, and Random Forest was only 2.8 percent better. A statistical test said that could just be luck.",
             "Aisa nahi hua. Elastic Net aur XGBoost saade andaze se bhi kuch kamzor rahe, aur Random Forest sirf 2.8 feesad behtar tha. Statistical test ke mutabiq yeh mehaz ittefaq bhi ho sakta tha."),
            (True,
             "So we investigated. This chart shows how prices of ghee, milk and rice change each month. That tall bar in the middle means that in 47 percent of months, the price did not change at all. The middle value is zero, but the average is +0.7.",
             "Chunancha hum ne is ki wajah talash ki. Yeh chart dikhata hai ke ghee, doodh aur chawal ki qeematein har mahine kitni badalti hain. Darmiyan wala lamba bar batata hai ke 47 feesad mahinon mein qeemat bilkul nahi badli. Darmiyani qeemat sifar hai, jab ke ausat +0.7 hai."),
            (True,
             "Our models were trained to hit the average, but they were judged on the middle value. The training goal and the exam did not match. Haris will show how we fixed it.",
             "Hamare models ko ausat ka nishana lene ki tarbiyat di gayi thi, jab ke un ki jaanch darmiyani qeemat par ho rahi thi. Yaani training ka maqsad aur imtehan ka miyaar mukhtalif thay. Is ka hal Haris pesh karenge."),
        ),
        engage=B("Ask for a show of hands before the first click. Most people expect ML to win, so the twist lands harder.",
                 "Pehle click se pehle haath bulund karwayein. Aksar log samajhte hain ke ML jeetega, is liye yeh mor zyada asar karta hai."),
        points=[B("Training goal = MSE loss (pushes predictions toward the average). Exam = MAE (rewards the middle value, the median).",
                  "Training ka maqsad = MSE loss (ausat ki taraf le jata hai). Imtehan = MAE (darmiyani qeemat yaani median ko pasand karta hai).")],
    ),
    # 10 FIX
    dict(
        speaker="Muhammad Haris", time="0:50",
        script=S(
            (False,
             "Thank you, Summiya. We made two fixes. First, we trained the model on the same goal we judge it by. This is called absolute-error loss. Second, we played it safe: the final forecast is 70 percent of the model's prediction, which pulls extreme guesses back toward 'no change'. We chose the final model using the validation data, never the test, so there was no cheating.",
             "Shukriya, Summiya. Hum ne do islahaat kin. Pehli: model ko usi maqsad par train kiya jis par us ki jaanch hoti hai; isay absolute-error loss kehte hain. Doosri: ehtiyaat ka pehlu. Aakhri forecast model ki peshgoi ka 70 feesad hota hai, jo intehai andazon ko 'koi tabdeeli nahi' ki taraf wapas le aata hai. Aakhri model ka intikhab validation data se kiya gaya, test data dekh kar nahi, is liye koi beimaani nahi hui."),
            (True,
             "Here is the result. In round one, the best model was only 2.8 percent better, which could have been luck. After the fix, it is 4.2 percent better, and the test confirms this is a real improvement.",
             "Natija yeh raha: pehle round mein behtareen model sirf 2.8 feesad behtar tha, jo ittefaq bhi ho sakta tha. Islah ke baad yeh 4.2 feesad behtar hai, aur test tasdeeq karta hai ke yeh haqeeqi behtari hai."),
            (True,
             "It predicts whether the price will go up or down correctly two times out of three. The typical error is about 11 rupees. And it still wins after we remove suspicious data.",
             "Qeemat barhegi ya ghategi, yeh model har teen mein se do martaba durust batata hai. Aam ghalti taqreeban 11 rupay hai, aur mashkook data hata dene ke baad bhi yeh behtar rehta hai."),
        ),
        points=[B("p = 0.006 means the chance that this improvement is luck is very small.",
                  "p = 0.006 ka matlab hai ke is behtari ke ittefaq hone ka imkaan bohat kam hai."),
                B("The 0.7 was also chosen on validation data, not on the test.",
                  "0.7 ka adad bhi validation data se chuna gaya, test se nahi.")],
    ),
    # 11 SHAP
    dict(
        speaker="Muhammad Haris", time="0:40",
        script=S(
            (False,
             "What did the model actually learn? To find out, we used SHAP. Think of a cricket team that scores 300 runs: SHAP tells you how many runs each player contributed. Here, the players are our clues.",
             "Model ne asal mein kya seekha? Yeh jaanne ke liye hum ne SHAP istemal kiya. Farz kijiye ek cricket team ne 300 runs banaye; SHAP batata hai ke har khiladi ne kitne runs ka hissa daala. Yahan khiladi hamare ishaare hain."),
            (True,
             "The longest bar is the most important clue: what the same food is doing across Pakistan. When atta gets more expensive nationally, your city usually follows the next month. Next come the season, and the fact that very high prices tend to come back down. And the city itself? Almost zero.",
             "Sab se lamba bar sab se aham ishaara hai: poore Pakistan mein usi khurak ka rujhaan. Jab atta mulk bhar mein mehnga hota hai to aap ke shehar mein bhi aam taur par agle mahine mehnga ho jata hai. Is ke baad mausam aata hai, aur yeh ke bohat zyada barhi hui qeematein aksar wapas neeche aati hain. Aur shehar ka asar? Taqreeban sifar."),
        ),
        points=[B("SHAP explains how the model thinks. It does not prove what causes prices to rise in the real world.",
                  "SHAP batata hai ke model kis tarah sochta hai; yeh saabit nahi karta ke asal duniya mein qeematein kis wajah se barhti hain.")],
    ),
    # 12 TRUST
    dict(
        speaker="Muhammad Haris", time="0:55",
        script=S(
            (False,
             "One number is not enough. We say: atta in Lahore will be 116 rupees, most likely between 110 and 122. That range comes from how wrong the model has been recently, a method called conformal prediction. We promised that 80 percent of real prices would fall inside the range, and in practice 82.6 percent did.",
             "Sirf ek adad kaafi nahi hota. Hum kehte hain ke Lahore mein atta 116 rupay hoga, aur ghaliban 110 se 122 rupay ke darmiyan. Yeh range is baat se banti hai ke model haal hi mein kitna ghalat raha; is tareeqe ko conformal prediction kehte hain. Hum ne wada kiya tha ke 80 feesad asli qeematein is range ke andar hongi, aur amli taur par 82.6 feesad andar rahin."),
            (True,
             "Second, the early warning. The question is: will the price jump by more than 10 percent next month? Only 9 out of 100 months have a jump, so a model that never warns would look 91 percent correct but be useless. Our model catches twice as many jumps in advance as the simple rule.",
             "Doosra hissa early warning hai. Sawal yeh hai: kya agle mahine qeemat mein 10 feesad se zyada izafa hoga? Har 100 mein se sirf 9 mahinon mein aisa izafa hota hai, is liye jo model kabhi warning na de woh bhi 91 feesad durust nazar aayega, lekin be-faida hoga. Hamara model saade usool ke muqable mein dugne izafe pehle se pakad leta hai."),
            (True,
             "Its AUC is 0.78, where 0.5 is a coin toss. It is weaker during crises, because floods and government decisions are not in the data.",
             "Is ka AUC 0.78 hai, jab ke 0.5 sikka uchaalne ke barabar hai. Bohran ke dauran yeh kamzor par jata hai, kyun ke selaab aur hukoomati faisle data mein shamil nahi hote."),
        ),
        points=[B("AUC 0.78 = 78 times out of 100, the model rates a jump month as riskier than a normal month.",
                  "AUC 0.78 = 100 mein se 78 martaba model izafe wale mahine ko aam mahine se zyada khatarnak qaraar deta hai."),
                B("About 1 in 4 warnings turns out to be a real jump; without the model it would be 1 in 11.",
                  "Taqreeban har 4 mein se 1 warning durust nikalti hai; model ke baghair yeh 11 mein se 1 hoti.")],
    ),
    # 13 FUTURE
    dict(
        speaker="Muhammad Haris", time="0:45",
        script=S(
            (False,
             "Finally, the real future: our forecast for September 2026, for all 62 series. Can you guess which food is amber in every city?",
             "Aakhir mein haqeeqi mustaqbil: September 2026 ki peshgoi, tamam 62 series ke liye. Kya aap andaza laga sakte hain ke kaun si cheez har shehar mein amber hai?"),
            (True, "(Let the dots appear.)", "(Nuqton ko zahir hone dein.)"),
            (True,
             "Atta and wheat, across the whole country. Eggs are red, as usual.",
             "Atta aur gandum, poore mulk mein. Ande hamesha ki tarah red hain."),
            (True,
             "For example, atta in Lahore: from 113 to 116 rupees, with a range of 110 to 122. Price committees and aid groups could act on this before the price jumps. There are limits too: we cover only 5 cities, and we cannot see floods or policy decisions coming.",
             "Misal ke taur par Lahore mein atta 113 se 116 rupay, aur range 110 se 122 rupay. Price committees aur imdadi idaare qeemat barhne se pehle is par amal kar sakte hain. Kuch hudood bhi hain: hum sirf 5 shehron ka ihaata karte hain, aur selaab ya hukoomati faislon ka pehle se andaza nahi laga sakte."),
        ),
        engage=B("Take 2–3 guesses before the second click.",
                 "Doosre click se pehle 2 se 3 andaze sunein."),
        points=[B("Red/amber/green comes from the warning model's risk score.",
                  "Red, amber aur green rang warning model ke risk score se aate hain.")],
    ),
    # 14 MEME
    dict(
        speaker="Muhammad Haris", time="0:30",
        script=S(
            (False,
             "And one last confession. After a whole semester of machine learning...",
             "Aur aakhir mein ek aitraaf. Poora semester machine learning karne ke baad..."),
            (True,
             "...62 series, random forests and SHAP, our conclusion is: atta prices will probably rise.",
             "...62 series, random forests aur SHAP ke baad hamara nateeja yeh hai: atta shayad mehnga hoga."),
            (True,
             "Meanwhile, every Pakistani ammi: 'Atta mehnga hoga.'",
             "Aur doosri taraf har Pakistani ammi: 'Atta mehnga hoga.'"),
            (True,
             "Fun fact: 'prices will always go up' really was one of our baselines. Ammi scores 57.9 percent; our model scores 66.6. So we beat Ammi by 8.7 points. Please don't tell her.",
             "Dilchasp baat yeh hai ke 'qeemat hamesha barhegi' wala andaza waqai hamara ek baseline tha. Ammi ka score 57.9 feesad aur hamare model ka 66.6 feesad. Yaani hum ne Ammi ko 8.7 points se maat de di. Bas unhein na batayein."),
            (True,
             "Thank you, Dr. Hayyat, and thank you all. We are happy to take your questions.",
             "Dr. Hayyat aur aap sab ka bohat shukriya. Ab hum aap ke sawalaat ke muntazir hain."),
        ),
        engage=B("Pause after the ammi line and let the class laugh.",
                 "Ammi wali line ke baad thora ruk jayein aur class ko hansne dein."),
        points=[B("57.9% = accuracy of always guessing 'up'; 66.6% = our model.",
                  "57.9% = hamesha 'barhegi' kehne ki durustgi; 66.6% = hamara model.")],
    ),
]

# (term, English meaning, Urdu meaning)
GLOSSARY = [
    ("Machine learning (ML)", "The computer learns patterns from data instead of us writing the rules.",
     "Computer khud data se patterns seekhta hai; qawaid hum nahi likhte."),
    ("Feature / clue", "An input given to the model, e.g. last month's change or the season.",
     "Model ko diya gaya input, maslan pichle mahine ki tabdeeli ya mausam."),
    ("Label / target", "What the model has to predict.", "Woh cheez jis ki model ne peshgoi karni hai."),
    ("Training", "Teaching the model using past data.", "Purane data se model ko sikhana."),
    ("Validation", "Separate data used to check and choose the model's settings.",
     "Alag rakha gaya data jis se model ki settings jaanchi aur chuni jaati hain."),
    ("Test", "Completely new data, used only once for the final result.",
     "Bilkul naya data, jo sirf aakhri natije ke liye ek baar istemal hota hai."),
    ("Data leakage", "Future information getting into training; results look falsely good.",
     "Mustaqbil ki maloomat ka training mein aa jana; natije ghalat taur par behtar nazar aate hain."),
    ("Baseline / simple guess", "'Next month's price = this month's price'.",
     "'Agle mahine ki qeemat = is mahine ki qeemat'."),
    ("Random Forest", "Many decision trees; the final answer is their average.",
     "Bohat se decision trees; aakhri jawab un ki ausat hota hai."),
    ("XGBoost", "Trees built one after another; each fixes the previous trees' mistakes.",
     "Trees ek ke baad ek bante hain; har naya tree pichli ghaltiyan durust karta hai."),
    ("Elastic Net", "A linear model that automatically reduces unhelpful clues.",
     "Linear model jo ghair mufeed ishaaron ka asar khud kam kar deta hai."),
    ("Overfitting", "The model memorises old data and fails on new data.",
     "Model purana data ratt leta hai aur naye data par nakaam ho jata hai."),
    ("Loss function", "The goal the model tries to minimise during training.",
     "Woh maqsad jise model training ke dauran kam se kam karne ki koshish karta hai."),
    ("MAE", "The average size of the error.", "Ghalti ka ausat hajm."),
    ("Shrinkage", "Final forecast = 0.7 × model, so extreme guesses are reduced.",
     "Aakhri forecast = 0.7 × model, taa ke intehai andaze kam hon."),
    ("Unsupervised learning", "Finding groups in data without any labels.", "Baghair label ke data mein groups talash karna."),
    ("PCA", "Compressing many measurements into a few, keeping most information.",
     "Bohat si pemaishon ko kam mein samet dena, aur zyada tar maloomat mehfooz rakhna."),
    ("K-means", "Putting similar items into the same group.", "Milti-julti cheezon ko ek group mein rakhna."),
    ("Conformal prediction", "Building a range around a forecast from the model's recent errors.",
     "Model ki haaliya ghaltiyon se forecast ke gird range banana."),
    ("Classifier", "A model that answers yes or no: will the price jump?",
     "Model jo haan ya nahi mein jawab deta hai: kya qeemat barhegi?"),
    ("AUC", "0.5 = coin toss, 1.0 = perfect. Ours is 0.78.", "0.5 = sikka uchaalna, 1.0 = mukammal. Hamara 0.78."),
    ("Recall", "Of all real jumps, how many we caught in advance.", "Tamam asli izafon mein se kitne pehle se pakre gaye."),
    ("Precision", "Of all warnings given, how many were correct.", "Di gayi tamam warnings mein se kitni durust thin."),
    ("SHAP", "Each clue's share of the credit, like each player's share of a team's runs.",
     "Har ishaare ka hissa, jaise team ke runs mein har khiladi ka hissa."),
    ("p-value", "Is the improvement luck? p < 0.05 means it's real. Ours is 0.006.",
     "Kya behtari ittefaq hai? p < 0.05 ka matlab haqeeqi hai. Hamara 0.006."),
]
