# Task: a Bhajans section

Songs to Hanuman, Rama, Krishna, Narayana, Srinivasa and Lakshmi, to sing at home or in a group. Nothing is built yet.

## What is wanted

- A **Bhajans** page, on the main page under Stotras and Vedas, next to Mangalam, and found by the home search
- For each song: the words in Kannada, Sanskrit and English letters, the refrain marked, a meaning in Kannada and English, the composer, the language and the source
- **Videos in the page:** two or three for each song, as small cards with the singer's name and the length. A tap plays the chosen one in the page, in YouTube's own player (`youtube-nocookie.com`, as the reading page does). The choice is remembered on the device. Nothing loads from YouTube before a tap, and nothing is copied
- **A song does not wait for a video.** Where there is none, or it was taken down, the page has the words and the meaning, and a **blank field, open and ready to type in**: "Paste a YouTube link here", with Save beside it. No button has to be pressed first. Once a link is saved, the video card stands in its place. The field is left out in print
- **Every video link can be typed over.** See "Your own video links" below
- The same bar at the top and the same Text options as the other pages
- Songs the site has already are linked, not written again: Hanuman Chalisa, Sundarkand Path, Bajrang Baan, Maaruti Raaya, Nama Ramayanam, Bhaja Govindam, Govinda Damodara Stotram, Krishnashtakam, Pallandu, the mangalams
- A group of short Srivaishnava chants for singing together: names of the Lord, the Azhwars and the acharyas

## Your own video links

- Each video card has an **Edit** button. It opens a field with the present link; type or paste another over it and press Save. Where there is no video, the blank field is there from the start
- Clearing the field and saving takes your own link away: the site's video comes back, or the blank field where there was none
- It takes the usual YouTube forms (`youtube.com/watch?v=`, `youtu.be/`, `/shorts/`, `/embed/`) with or without a start time. Only the 11-letter video number and the time are kept from it, and the address is built anew from them, so nothing else that is typed can get into the page
- Anything else is not saved, and the page says so: "This is not a YouTube link"
- A name for the card can be typed too, such as the singer. It is shown as plain text
- The link is kept on that device only (localStorage), for that one reader. It is not sent anywhere and does not change the site for others. The backup in Settings, and sharing between devices, take it along with the other choices; the short profile codes do not change
- **Back to the site's video** brings the first one back, for one card or for all
- If a video may not be played in other pages, the card says so and opens it on YouTube
- To change a video for everyone: one line in `data/bhajans/videos.txt` (`song | video | singer | length`), then build. The page reads its videos only from there, so none is written into the code

## Songs and videos to pick from

The owner's rule: **M.S. Subbulakshmi's recording is used wherever there is one.** It stands first, marked as chosen, and plays first on the page; the others are there to pick instead. For Sundarkand Path it is Ashwinkumar Pathak, and Rasraj Ji Maharaj stands beside her for Hanuman Chalisa. No recording of hers was found for the songs without the mark. For those the owner says which to keep, by number. Each was checked on December 31, 2026: it opens and may be embedded. They were matched by title and singer and **have not been listened to**. The composers come from general knowledge and the video titles; check each in a written source.


### Hanuman


**Hanuman Chalisa** · Tulsidas · Awadhi  
On the site already (`hanuman-chalisa`): link to it and add the videos. The owner asked for both M.S. Subbulakshmi and Rasraj Ji Maharaj.

| [<img src="https://i.ytimg.com/vi/IYur26JAAqo/mqdefault.jpg" width="200" alt="M.S. Subbulakshmi">](https://www.youtube.com/watch?v=IYur26JAAqo) | [<img src="https://i.ytimg.com/vi/BLlTFapgvOo/mqdefault.jpg" width="200" alt="Rasraj Ji Maharaj">](https://www.youtube.com/watch?v=BLlTFapgvOo) | [<img src="https://i.ytimg.com/vi/Yq5E2v_8D0Q/mqdefault.jpg" width="200" alt="Rasraj Ji Maharaj, 11 times">](https://www.youtube.com/watch?v=Yq5E2v_8D0Q) |
|---|---|---|
| **1** ✓ **chosen** · M.S. Subbulakshmi<br>10:07 · `IYur26JAAqo` | **2** ✓ **chosen** · Rasraj Ji Maharaj<br>4:18 · `BLlTFapgvOo` | **3** Rasraj Ji Maharaj, 11 times<br>47:15 · `Yq5E2v_8D0Q` |

**Sundarkand Path** · Tulsidas, Ramcharitmanas · Awadhi  
On the site already (`awadhi-sundarakandam-path`): link to it and add the videos. The owner asked for Ashwinkumar Pathak. The one on his own channel (`bzi735yAse4`) may not be embedded, so it stays a link.

| [<img src="https://i.ytimg.com/vi/3bBXbmvHteU/mqdefault.jpg" width="200" alt="Ashwinkumar Pathak, with Chalisa and Aarti">](https://www.youtube.com/watch?v=3bBXbmvHteU) | [<img src="https://i.ytimg.com/vi/-zkJa4tz3WU/mqdefault.jpg" width="200" alt="Ashwinkumar Pathak, unhurried">](https://www.youtube.com/watch?v=-zkJa4tz3WU) | [<img src="https://i.ytimg.com/vi/QjSpUgnEPLU/mqdefault.jpg" width="200" alt="Ashwinkumar Pathak, with the words in Hindi">](https://www.youtube.com/watch?v=QjSpUgnEPLU) |
|---|---|---|
| **1** ✓ **chosen** · Ashwinkumar Pathak, with Chalisa and Aarti<br>101:21 · `3bBXbmvHteU` | **2** Ashwinkumar Pathak, unhurried<br>109:56 · `-zkJa4tz3WU` | **3** Ashwinkumar Pathak, with the words in Hindi<br>103:52 · `QjSpUgnEPLU` |

**Veera Hanuma bahu parakrama** · Purandaradasa · Kannada

| [<img src="https://i.ytimg.com/vi/c8uf4yWQiMg/mqdefault.jpg" width="200" alt="Dr. Vidyabhushana">](https://www.youtube.com/watch?v=c8uf4yWQiMg) | [<img src="https://i.ytimg.com/vi/0ZkXbKXQ174/mqdefault.jpg" width="200" alt="Pandit Venkatesh Kumar">](https://www.youtube.com/watch?v=0ZkXbKXQ174) | [<img src="https://i.ytimg.com/vi/pJsqe8xEvFQ/mqdefault.jpg" width="200" alt="Aradhya Rao">](https://www.youtube.com/watch?v=pJsqe8xEvFQ) |
|---|---|---|
| **1** Dr. Vidyabhushana<br>5:11 · `c8uf4yWQiMg` | **2** Pandit Venkatesh Kumar<br>7:52 · `0ZkXbKXQ174` | **3** Aradhya Rao<br>4:02 · `pJsqe8xEvFQ` |

**Pavamana jagada prana** · Vijayadasa · Kannada

| [<img src="https://i.ytimg.com/vi/t1q7Opz5urg/mqdefault.jpg" width="200" alt="Dr. Vidyabhushana, with the words in Kannada">](https://www.youtube.com/watch?v=t1q7Opz5urg) | [<img src="https://i.ytimg.com/vi/TZKKlyiinAs/mqdefault.jpg" width="200" alt="Puttur Narasimha Nayak">](https://www.youtube.com/watch?v=TZKKlyiinAs) | [<img src="https://i.ytimg.com/vi/OcaEyQv1Uhg/mqdefault.jpg" width="200" alt="Rahul Vellal">](https://www.youtube.com/watch?v=OcaEyQv1Uhg) |
|---|---|---|
| **1** Dr. Vidyabhushana, with the words in Kannada<br>6:34 · `t1q7Opz5urg` | **2** Puttur Narasimha Nayak<br>5:58 · `TZKKlyiinAs` | **3** Rahul Vellal<br>6:10 · `OcaEyQv1Uhg` |

**Hanumana matave Hariya matavu** · Purandaradasa · Kannada  
Sung in the Madhva tradition. The owner said yes on January 1, 2027.

| [<img src="https://i.ytimg.com/vi/fmX4z1qMpDY/mqdefault.jpg" width="200" alt="Dr. M. Balamuralikrishna">](https://www.youtube.com/watch?v=fmX4z1qMpDY) | [<img src="https://i.ytimg.com/vi/Lh7KMs5peZ0/mqdefault.jpg" width="200" alt="Mysore Ramachandrachar">](https://www.youtube.com/watch?v=Lh7KMs5peZ0) | [<img src="https://i.ytimg.com/vi/1DP6xEARn7s/mqdefault.jpg" width="200" alt="Bhajanamruta Group, Ramakrishna Ashrama">](https://www.youtube.com/watch?v=1DP6xEARn7s) |
|---|---|---|
| **1** Dr. M. Balamuralikrishna<br>3:49 · `fmX4z1qMpDY` | **2** Mysore Ramachandrachar<br>5:16 · `Lh7KMs5peZ0` | **3** Bhajanamruta Group, Ramakrishna Ashrama<br>4:10 · `1DP6xEARn7s` |

**Eshtu sahasavantha** · Vadiraja · Kannada  
By an acharya of the Madhva tradition, on the deeds of Hanuman. The owner said yes on January 1, 2027.

| [<img src="https://i.ytimg.com/vi/J52TTXUqbmQ/mqdefault.jpg" width="200" alt="Dr. Vidyabhushana">](https://www.youtube.com/watch?v=J52TTXUqbmQ) | [<img src="https://i.ytimg.com/vi/O9Y5AVY0PgQ/mqdefault.jpg" width="200" alt="Daasoham, shorter">](https://www.youtube.com/watch?v=O9Y5AVY0PgQ) | [<img src="https://i.ytimg.com/vi/XEDFYb7Bu4w/mqdefault.jpg" width="200" alt="Mysore Ramachandrachar">](https://www.youtube.com/watch?v=XEDFYb7Bu4w) |
|---|---|---|
| **1** Dr. Vidyabhushana<br>16:52 · `J52TTXUqbmQ` | **2** Daasoham, shorter<br>7:20 · `O9Y5AVY0PgQ` | **3** Mysore Ramachandrachar<br>13:03 · `XEDFYb7Bu4w` |

**Geddeyo Hanumantha** · Purandaradasa · Kannada

| [<img src="https://i.ytimg.com/vi/VPFkp4cZ0UU/mqdefault.jpg" width="200" alt="Dr. Vidyabhushana">](https://www.youtube.com/watch?v=VPFkp4cZ0UU) | [<img src="https://i.ytimg.com/vi/1nWPT0hj6xU/mqdefault.jpg" width="200" alt="Parimala Vyasarao">](https://www.youtube.com/watch?v=1nWPT0hj6xU) | [<img src="https://i.ytimg.com/vi/O4VkqzIdr6M/mqdefault.jpg" width="200" alt="Avasarala Kanyakumari (channel)">](https://www.youtube.com/watch?v=O4VkqzIdr6M) |
|---|---|---|
| **1** Dr. Vidyabhushana<br>6:47 · `VPFkp4cZ0UU` | **2** Parimala Vyasarao<br>4:30 · `1nWPT0hj6xU` | **3** Avasarala Kanyakumari (channel)<br>3:29 · `O4VkqzIdr6M` |

**Anjaneya anilaja Hanumantha** · Annamacharya · Telugu

| [<img src="https://i.ytimg.com/vi/SWBvUR8Z584/mqdefault.jpg" width="200" alt="G. Balakrishna Prasad">](https://www.youtube.com/watch?v=SWBvUR8Z584) | [<img src="https://i.ytimg.com/vi/kgz1uMeMiJ4/mqdefault.jpg" width="200" alt="Raghu Nittala (channel)">](https://www.youtube.com/watch?v=kgz1uMeMiJ4) | [<img src="https://i.ytimg.com/vi/Spn50hvctsw/mqdefault.jpg" width="200" alt="Dr. Dwaram Tyagaraj">](https://www.youtube.com/watch?v=Spn50hvctsw) |
|---|---|---|
| **1** G. Balakrishna Prasad<br>7:05 · `SWBvUR8Z584` | **2** Raghu Nittala (channel)<br>7:07 · `kgz1uMeMiJ4` | **3** Dr. Dwaram Tyagaraj<br>7:02 · `Spn50hvctsw` |

**Mangambudhi Hanumantha** · Annamacharya · Telugu

| [<img src="https://i.ytimg.com/vi/1e4ZDnFfBDk/mqdefault.jpg" width="200" alt="G. Balakrishna Prasad">](https://www.youtube.com/watch?v=1e4ZDnFfBDk) | [<img src="https://i.ytimg.com/vi/P_qY_6KUxiE/mqdefault.jpg" width="200" alt="with the words and meaning">](https://www.youtube.com/watch?v=P_qY_6KUxiE) | [<img src="https://i.ytimg.com/vi/IFEIa9sNim4/mqdefault.jpg" width="200" alt="INRECO recording">](https://www.youtube.com/watch?v=IFEIa9sNim4) |
|---|---|---|
| **1** G. Balakrishna Prasad<br>8:49 · `1e4ZDnFfBDk` | **2** with the words and meaning<br>8:34 · `P_qY_6KUxiE` | **3** INRECO recording<br>7:45 · `IFEIa9sNim4` |

**Pahi Rama duta** · Tyagaraja, raga Vasantavarali · To check

| [<img src="https://i.ytimg.com/vi/njXgGhnB11s/mqdefault.jpg" width="200" alt="Dr. M. Balamuralikrishna">](https://www.youtube.com/watch?v=njXgGhnB11s) | [<img src="https://i.ytimg.com/vi/uT3DmuPMKaU/mqdefault.jpg" width="200" alt="Hyderabad Brothers">](https://www.youtube.com/watch?v=uT3DmuPMKaU) | [<img src="https://i.ytimg.com/vi/ffBbA-CW_rI/mqdefault.jpg" width="200" alt="Sivasri Skandaprasad">](https://www.youtube.com/watch?v=ffBbA-CW_rI) |
|---|---|---|
| **1** Dr. M. Balamuralikrishna<br>9:06 · `njXgGhnB11s` | **2** Hyderabad Brothers<br>3:00 · `uT3DmuPMKaU` | **3** Sivasri Skandaprasad<br>5:27 · `ffBbA-CW_rI` |

**Pavanatmaja agaccha** · Muthuswami Dikshitar, raga Nattai · Sanskrit

| [<img src="https://i.ytimg.com/vi/nDPTkqrkC1U/mqdefault.jpg" width="200" alt="Maharajapuram Santhanam">](https://www.youtube.com/watch?v=nDPTkqrkC1U) | [<img src="https://i.ytimg.com/vi/hAT6a6yc920/mqdefault.jpg" width="200" alt="Sikkil Gurucharan">](https://www.youtube.com/watch?v=hAT6a6yc920) | [<img src="https://i.ytimg.com/vi/nzzXucK6B78/mqdefault.jpg" width="200" alt="Sangeetha Narayanan">](https://www.youtube.com/watch?v=nzzXucK6B78) |
|---|---|---|
| **1** Maharajapuram Santhanam<br>10:55 · `nDPTkqrkC1U` | **2** Sikkil Gurucharan<br>10:11 · `hAT6a6yc920` | **3** Sangeetha Narayanan<br>5:13 · `nzzXucK6B78` |

**Mangal murati Marut nandan** · Tulsidas, Vinaya Patrika · Braj  
Not the newer film-style song that starts almost the same way.

| [<img src="https://i.ytimg.com/vi/YK4ESWGX36M/mqdefault.jpg" width="200" alt="Sanatan Gaan">](https://www.youtube.com/watch?v=YK4ESWGX36M) | [<img src="https://i.ytimg.com/vi/HlwKZKchYyA/mqdefault.jpg" width="200" alt="Divine Bhajans">](https://www.youtube.com/watch?v=HlwKZKchYyA) | [<img src="https://i.ytimg.com/vi/3uqAHT338EQ/mqdefault.jpg" width="200" alt="Sacred Threads, Vinaya Patrika verse 36">](https://www.youtube.com/watch?v=3uqAHT338EQ) |
|---|---|---|
| **1** Sanatan Gaan<br>7:17 · `YK4ESWGX36M` | **2** Divine Bhajans<br>4:35 · `HlwKZKchYyA` | **3** Sacred Threads, Vinaya Patrika verse 36<br>4:05 · `3uqAHT338EQ` |

**Sankat Mochan Hanuman Ashtak** · Tulsidas · Hindi  
The Hanumad Ashtakams on the site are other texts.

| [<img src="https://i.ytimg.com/vi/HH_a6aRO1TE/mqdefault.jpg" width="200" alt="Hariharan, with the words">](https://www.youtube.com/watch?v=HH_a6aRO1TE) | [<img src="https://i.ytimg.com/vi/1zS2sgVEjvs/mqdefault.jpg" width="200" alt="Hari Om Sharan">](https://www.youtube.com/watch?v=1zS2sgVEjvs) | [<img src="https://i.ytimg.com/vi/qI1fKjzo53c/mqdefault.jpg" width="200" alt="Rasraj Ji Maharaj">](https://www.youtube.com/watch?v=qI1fKjzo53c) |
|---|---|---|
| **1** Hariharan, with the words<br>6:14 · `HH_a6aRO1TE` | **2** Hari Om Sharan<br>7:02 · `1zS2sgVEjvs` | **3** Rasraj Ji Maharaj<br>3:24 · `qI1fKjzo53c` |

**Maaruti Raaya** · Author not named · Marathi  
On the site already (`maaruti-raaya`): link to it and add the videos.

| [<img src="https://i.ytimg.com/vi/a_OqPShnjFQ/mqdefault.jpg" width="200" alt="Udayalur Balarama Bhagavathar">](https://www.youtube.com/watch?v=a_OqPShnjFQ) | [<img src="https://i.ytimg.com/vi/xvBsjoBKrWE/mqdefault.jpg" width="200" alt="Tirumala Vaibhavam">](https://www.youtube.com/watch?v=xvBsjoBKrWE) | [<img src="https://i.ytimg.com/vi/lSV8nvI93nE/mqdefault.jpg" width="200" alt="Sreehari Bhajana Sangam">](https://www.youtube.com/watch?v=lSV8nvI93nE) |
|---|---|---|
| **1** Udayalur Balarama Bhagavathar<br>2:15 · `a_OqPShnjFQ` | **2** Tirumala Vaibhavam<br>4:45 · `xvBsjoBKrWE` | **3** Sreehari Bhajana Sangam<br>3:44 · `lSV8nvI93nE` |

**Anjaneya veera Hanumantha shoora** · Author not found yet · Names, for group singing  
Needs a written source for the words.

| [<img src="https://i.ytimg.com/vi/q4VdgCfn2C0/mqdefault.jpg" width="200" alt="Vibha Rao">](https://www.youtube.com/watch?v=q4VdgCfn2C0) | [<img src="https://i.ytimg.com/vi/YmXlvj-vqKM/mqdefault.jpg" width="200" alt="Radio Sai, for singing along">](https://www.youtube.com/watch?v=YmXlvj-vqKM) | [<img src="https://i.ytimg.com/vi/9W3a3M4aCN4/mqdefault.jpg" width="200" alt="LSM Spiritual, Tamil channel">](https://www.youtube.com/watch?v=9W3a3M4aCN4) |
|---|---|---|
| **1** Vibha Rao<br>2:58 · `q4VdgCfn2C0` | **2** Radio Sai, for singing along<br>4:02 · `YmXlvj-vqKM` | **3** LSM Spiritual, Tamil channel<br>2:05 · `9W3a3M4aCN4` |

**Rama Lakshmana Janaki, jai bolo Hanuman ki** · Traditional · Names, for group singing

| [<img src="https://i.ytimg.com/vi/igzmVXY5FkM/mqdefault.jpg" width="200" alt="Radio Sai, for singing along">](https://www.youtube.com/watch?v=igzmVXY5FkM) | [<img src="https://i.ytimg.com/vi/mZN2WCYCAW0/mqdefault.jpg" width="200" alt="Hemant Chauhan">](https://www.youtube.com/watch?v=mZN2WCYCAW0) | [<img src="https://i.ytimg.com/vi/GlNYmcInb7U/mqdefault.jpg" width="200" alt="long dhun">](https://www.youtube.com/watch?v=GlNYmcInb7U) |
|---|---|---|
| **1** Radio Sai, for singing along<br>3:27 · `igzmVXY5FkM` | **2** Hemant Chauhan<br>3:05 · `mZN2WCYCAW0` | **3** long dhun<br>45:57 · `GlNYmcInb7U` |

**Aarti keeje Hanuman lala ki** · Traditional, author to check · Hindi

| [<img src="https://i.ytimg.com/vi/r7GJ8GoGSD8/mqdefault.jpg" width="200" alt="Hariharan">](https://www.youtube.com/watch?v=r7GJ8GoGSD8) | [<img src="https://i.ytimg.com/vi/ijxRwMmx8r4/mqdefault.jpg" width="200" alt="Hari Om Sharan, with the words">](https://www.youtube.com/watch?v=ijxRwMmx8r4) | [<img src="https://i.ytimg.com/vi/DUNYVi_YOq8/mqdefault.jpg" width="200" alt="Lakhbir Singh Lakkha, with the words">](https://www.youtube.com/watch?v=DUNYVi_YOq8) |
|---|---|---|
| **1** Hariharan<br>4:51 · `r7GJ8GoGSD8` | **2** Hari Om Sharan, with the words<br>5:51 · `ijxRwMmx8r4` | **3** Lakhbir Singh Lakkha, with the words<br>5:49 · `DUNYVi_YOq8` |

### Rama


**Nama Ramayanam** · Traditional · Sanskrit  
On the site already (`naamaraamaayana`): link to it and add the videos.

| [<img src="https://i.ytimg.com/vi/gCXIUgHPdaM/mqdefault.jpg" width="200" alt="M.S. Subbulakshmi, with the words">](https://www.youtube.com/watch?v=gCXIUgHPdaM) | [<img src="https://i.ytimg.com/vi/K9icTWqssTo/mqdefault.jpg" width="200" alt="Sathyanarayan">](https://www.youtube.com/watch?v=K9icTWqssTo) | [<img src="https://i.ytimg.com/vi/SY6Wp5e-x7s/mqdefault.jpg" width="200" alt="Ashwini, Kannada channel">](https://www.youtube.com/watch?v=SY6Wp5e-x7s) |
|---|---|---|
| **1** ✓ **chosen** · M.S. Subbulakshmi, with the words<br>11:33 · `gCXIUgHPdaM` | **2** Sathyanarayan<br>11:45 · `K9icTWqssTo` | **3** Ashwini, Kannada channel<br>9:41 · `SY6Wp5e-x7s` |

**Pibare Rama rasam** · Sadashiva Brahmendra · Sanskrit

| [<img src="https://i.ytimg.com/vi/tc6ROo1iXBE/mqdefault.jpg" width="200" alt="M.S. Subbulakshmi">](https://www.youtube.com/watch?v=tc6ROo1iXBE) | [<img src="https://i.ytimg.com/vi/nPwATzoCfCE/mqdefault.jpg" width="200" alt="Dr. M. Balamuralikrishna, live, with the words">](https://www.youtube.com/watch?v=nPwATzoCfCE) | [<img src="https://i.ytimg.com/vi/9ysp4Hh7tsg/mqdefault.jpg" width="200" alt="Bhakti School, a group">](https://www.youtube.com/watch?v=9ysp4Hh7tsg) |
|---|---|---|
| **1** ✓ **chosen** · M.S. Subbulakshmi<br>4:24 · `tc6ROo1iXBE` | **2** Dr. M. Balamuralikrishna, live, with the words<br>7:08 · `nPwATzoCfCE` | **3** Bhakti School, a group<br>2:45 · `9ysp4Hh7tsg` |

**Rama Kodanda Rama** · Tyagaraja, raga Bhairavi · Telugu

| [<img src="https://i.ytimg.com/vi/-L0yzuh1CQE/mqdefault.jpg" width="200" alt="Bombay Sisters">](https://www.youtube.com/watch?v=-L0yzuh1CQE) | [<img src="https://i.ytimg.com/vi/EkPozSmdbBs/mqdefault.jpg" width="200" alt="Pavani Vasa">](https://www.youtube.com/watch?v=EkPozSmdbBs) | [<img src="https://i.ytimg.com/vi/8evfSUbdXmM/mqdefault.jpg" width="200" alt="Dr. M. Balamuralikrishna">](https://www.youtube.com/watch?v=8evfSUbdXmM) |
|---|---|---|
| **1** Bombay Sisters<br>9:16 · `-L0yzuh1CQE` | **2** Pavani Vasa<br>6:58 · `EkPozSmdbBs` | **3** Dr. M. Balamuralikrishna<br>7:11 · `8evfSUbdXmM` |

**Ananta kalyana gunabhirama** · Not found yet · To check  
Written both gunabhirama and gunabdhi Rama. Settle the wording from a written source.

| [<img src="https://i.ytimg.com/vi/-zQjze8zvho/mqdefault.jpg" width="200" alt="Sowmya Nandan">](https://www.youtube.com/watch?v=-zQjze8zvho) | [<img src="https://i.ytimg.com/vi/fupuQ9xuy7k/mqdefault.jpg" width="200" alt="Hariya Charana, Kannada">](https://www.youtube.com/watch?v=fupuQ9xuy7k) | [<img src="https://i.ytimg.com/vi/HvR78zx7ULM/mqdefault.jpg" width="200" alt="Rekha's Musical Spectrum">](https://www.youtube.com/watch?v=HvR78zx7ULM) |
|---|---|---|
| **1** Sowmya Nandan<br>4:55 · `-zQjze8zvho` | **2** Hariya Charana, Kannada<br>4:12 · `fupuQ9xuy7k` | **3** Rekha's Musical Spectrum<br>4:08 · `HvR78zx7ULM` |

**Sri Ramachandra kripalu bhaja mana** · Tulsidas · Awadhi and Sanskrit

| [<img src="https://i.ytimg.com/vi/IUwUrSZwVAQ/mqdefault.jpg" width="200" alt="M.S. Subbulakshmi">](https://www.youtube.com/watch?v=IUwUrSZwVAQ) | [<img src="https://i.ytimg.com/vi/MyNSOu-Fl-k/mqdefault.jpg" width="200" alt="Sooryagayathri">](https://www.youtube.com/watch?v=MyNSOu-Fl-k) | [<img src="https://i.ytimg.com/vi/lef0NxqgHAM/mqdefault.jpg" width="200" alt="Lata Mangeshkar">](https://www.youtube.com/watch?v=lef0NxqgHAM) |
|---|---|---|
| **1** ✓ **chosen** · M.S. Subbulakshmi<br>8:21 · `IUwUrSZwVAQ` | **2** Sooryagayathri<br>5:24 · `MyNSOu-Fl-k` | **3** Lata Mangeshkar<br>5:16 · `lef0NxqgHAM` |

**Rama nama payasakke** · Purandaradasa · Kannada

| [<img src="https://i.ytimg.com/vi/fA0zsZ1hV4c/mqdefault.jpg" width="200" alt="Sangeetha Katti">](https://www.youtube.com/watch?v=fA0zsZ1hV4c) | [<img src="https://i.ytimg.com/vi/PIHcZjc5Z8s/mqdefault.jpg" width="200" alt="Priya Sisters">](https://www.youtube.com/watch?v=PIHcZjc5Z8s) | [<img src="https://i.ytimg.com/vi/W4ks-GXNBkE/mqdefault.jpg" width="200" alt="Mani Krishnaswamy">](https://www.youtube.com/watch?v=W4ks-GXNBkE) |
|---|---|---|
| **1** Sangeetha Katti<br>8:03 · `fA0zsZ1hV4c` | **2** Priya Sisters<br>6:17 · `PIHcZjc5Z8s` | **3** Mani Krishnaswamy<br>5:25 · `W4ks-GXNBkE` |

### Krishna


**Jagadoddharana** · Purandaradasa · Kannada  
The sample: make this one first and show it to the owner.

| [<img src="https://i.ytimg.com/vi/x9JpDPnnJdU/mqdefault.jpg" width="200" alt="M.S. Subbulakshmi">](https://www.youtube.com/watch?v=x9JpDPnnJdU) | [<img src="https://i.ytimg.com/vi/P-Z90NNbD6U/mqdefault.jpg" width="200" alt="Dr. Vidyabhushana, with the words in Kannada">](https://www.youtube.com/watch?v=P-Z90NNbD6U) | [<img src="https://i.ytimg.com/vi/trS7T3sSWyM/mqdefault.jpg" width="200" alt="Rahul Vellal">](https://www.youtube.com/watch?v=trS7T3sSWyM) |
|---|---|---|
| **1** ✓ **chosen** · M.S. Subbulakshmi<br>6:10 · `x9JpDPnnJdU` | **2** Dr. Vidyabhushana, with the words in Kannada<br>7:50 · `P-Z90NNbD6U` | **3** Rahul Vellal<br>7:45 · `trS7T3sSWyM` |

**Krishna nee begane baro** · Vyasatirtha · Kannada

| [<img src="https://i.ytimg.com/vi/0R3GocB2xPo/mqdefault.jpg" width="200" alt="Rahul Vellal">](https://www.youtube.com/watch?v=0R3GocB2xPo) | [<img src="https://i.ytimg.com/vi/iYSDedbECG8/mqdefault.jpg" width="200" alt="Ranjani and Gayatri">](https://www.youtube.com/watch?v=iYSDedbECG8) | [<img src="https://i.ytimg.com/vi/14uTxObrF8w/mqdefault.jpg" width="200" alt="Bhargavi Venkatram">](https://www.youtube.com/watch?v=14uTxObrF8w) |
|---|---|---|
| **1** Rahul Vellal<br>7:31 · `0R3GocB2xPo` | **2** Ranjani and Gayatri<br>9:40 · `iYSDedbECG8` | **3** Bhargavi Venkatram<br>14:58 · `14uTxObrF8w` |

**Bhaja Govindam** · Shankaracharya · Sanskrit  
On the site already (`bhajagovindam`): link to it and add the videos.

| [<img src="https://i.ytimg.com/vi/Go-mAJpH6_w/mqdefault.jpg" width="200" alt="M.S. Subbulakshmi">](https://www.youtube.com/watch?v=Go-mAJpH6_w) | [<img src="https://i.ytimg.com/vi/noYKaEjwEeE/mqdefault.jpg" width="200" alt="all the verses, guided chant">](https://www.youtube.com/watch?v=noYKaEjwEeE) | [<img src="https://i.ytimg.com/vi/QpB1GMltVf8/mqdefault.jpg" width="200" alt="Yuga Singun">](https://www.youtube.com/watch?v=QpB1GMltVf8) |
|---|---|---|
| **1** ✓ **chosen** · M.S. Subbulakshmi<br>11:00 · `Go-mAJpH6_w` | **2** all the verses, guided chant<br>32:31 · `noYKaEjwEeE` | **3** Yuga Singun<br>12:58 · `QpB1GMltVf8` |

### Narayana, Srinivasa and Lakshmi


**Sriman Narayana, sripadame sharanu** · Annamacharya, raga Bowli · Telugu

| [<img src="https://i.ytimg.com/vi/cr63nowhN_U/mqdefault.jpg" width="200" alt="M.S. Subbulakshmi, with the words">](https://www.youtube.com/watch?v=cr63nowhN_U) | [<img src="https://i.ytimg.com/vi/s2MT2Y5aYbc/mqdefault.jpg" width="200" alt="S. Aishwarya and S. Saundarya">](https://www.youtube.com/watch?v=s2MT2Y5aYbc) | [<img src="https://i.ytimg.com/vi/fbDl0HNh5Tw/mqdefault.jpg" width="200" alt="Sooryagayathri">](https://www.youtube.com/watch?v=fbDl0HNh5Tw) |
|---|---|---|
| **1** ✓ **chosen** · M.S. Subbulakshmi, with the words<br>4:38 · `cr63nowhN_U` | **2** S. Aishwarya and S. Saundarya<br>5:18 · `s2MT2Y5aYbc` | **3** Sooryagayathri<br>7:24 · `fbDl0HNh5Tw` |

**Sriman Narayana Narayana Hari Hari** · Traditional dhun · Sanskrit and Hindi  
A different song with nearly the same name. The owner says if one or both.

| [<img src="https://i.ytimg.com/vi/MuVrsDfgwI0/mqdefault.jpg" width="200" alt="dhun, for singing along">](https://www.youtube.com/watch?v=MuVrsDfgwI0) | [<img src="https://i.ytimg.com/vi/B6PNuUtUdS0/mqdefault.jpg" width="200" alt="Vishnu Saadhana">](https://www.youtube.com/watch?v=B6PNuUtUdS0) | [<img src="https://i.ytimg.com/vi/zMHY74QKHA4/mqdefault.jpg" width="200" alt="Jai Jai TV">](https://www.youtube.com/watch?v=zMHY74QKHA4) |
|---|---|---|
| **1** dhun, for singing along<br>19:24 · `MuVrsDfgwI0` | **2** Vishnu Saadhana<br>8:05 · `B6PNuUtUdS0` | **3** Jai Jai TV<br>20:20 · `zMHY74QKHA4` |

**Hari mhana tumhi Govind mhana** · Not found yet · Marathi  
Needs a written source for the words.

| [<img src="https://i.ytimg.com/vi/Glw0NV7UTOo/mqdefault.jpg" width="200" alt="the owner's own pick">](https://www.youtube.com/watch?v=Glw0NV7UTOo) | [<img src="https://i.ytimg.com/vi/sMLsZnVawmw/mqdefault.jpg" width="200" alt="Rahul Vellal">](https://www.youtube.com/watch?v=sMLsZnVawmw) | [<img src="https://i.ytimg.com/vi/piNlqcNVf9o/mqdefault.jpg" width="200" alt="Radhe Krishna Mandal">](https://www.youtube.com/watch?v=piNlqcNVf9o) |
|---|---|---|
| **1** the owner's own pick<br>4:45 · `Glw0NV7UTOo` | **2** Rahul Vellal<br>5:15 · `sMLsZnVawmw` | **3** Radhe Krishna Mandal<br>4:30 · `piNlqcNVf9o` |

**Hari smarane mado** · Purandaradasa · Kannada  
The owner may leave this out.

| [<img src="https://i.ytimg.com/vi/ugqqBVWPMAQ/mqdefault.jpg" width="200" alt="M.L. Vasanthakumari">](https://www.youtube.com/watch?v=ugqqBVWPMAQ) | [<img src="https://i.ytimg.com/vi/7NsZgeSMP0M/mqdefault.jpg" width="200" alt="Sudha Raghunathan, with an ugabhoga">](https://www.youtube.com/watch?v=7NsZgeSMP0M) | [<img src="https://i.ytimg.com/vi/H8fWwpOOtZM/mqdefault.jpg" width="200" alt="Venkatesh Ramachandra">](https://www.youtube.com/watch?v=H8fWwpOOtZM) |
|---|---|---|
| **1** M.L. Vasanthakumari<br>3:11 · `ugqqBVWPMAQ` | **2** Sudha Raghunathan, with an ugabhoga<br>5:52 · `7NsZgeSMP0M` | **3** Venkatesh Ramachandra<br>7:42 · `H8fWwpOOtZM` |

**Bhagyada Lakshmi baramma** · Purandaradasa · Kannada

| [<img src="https://i.ytimg.com/vi/zmHsP1CN_aA/mqdefault.jpg" width="200" alt="M.S. Subbulakshmi">](https://www.youtube.com/watch?v=zmHsP1CN_aA) | [<img src="https://i.ytimg.com/vi/4WhkXpC2iqg/mqdefault.jpg" width="200" alt="Sooryagayathri">](https://www.youtube.com/watch?v=4WhkXpC2iqg) | [<img src="https://i.ytimg.com/vi/C87zSHxC5Ik/mqdefault.jpg" width="200" alt="Pandit Bhimsen Joshi">](https://www.youtube.com/watch?v=C87zSHxC5Ik) |
|---|---|---|
| **1** ✓ **chosen** · M.S. Subbulakshmi<br>3:16 · `zmHsP1CN_aA` | **2** Sooryagayathri<br>6:37 · `4WhkXpC2iqg` | **3** Pandit Bhimsen Joshi<br>6:52 · `C87zSHxC5Ik` |

**Brahmam okate** · Annamacharya · Telugu

| [<img src="https://i.ytimg.com/vi/jLQqWQW4S4s/mqdefault.jpg" width="200" alt="Sooryagayathri and Rahul Vellal">](https://www.youtube.com/watch?v=jLQqWQW4S4s) | [<img src="https://i.ytimg.com/vi/lL719S81FS0/mqdefault.jpg" width="200" alt="Sudha Ragunathan">](https://www.youtube.com/watch?v=lL719S81FS0) | [<img src="https://i.ytimg.com/vi/JMzVXaX80aE/mqdefault.jpg" width="200" alt="S. Aishwarya and S. Saundarya">](https://www.youtube.com/watch?v=JMzVXaX80aE) |
|---|---|---|
| **1** Sooryagayathri and Rahul Vellal<br>5:12 · `jLQqWQW4S4s` | **2** Sudha Ragunathan<br>6:12 · `lL719S81FS0` | **3** S. Aishwarya and S. Saundarya<br>6:15 · `JMzVXaX80aE` |

**Govinda namavali, Srinivasa Govinda** · Traditional · Telugu and Sanskrit

| [<img src="https://i.ytimg.com/vi/ElaFhqpijH0/mqdefault.jpg" width="200" alt="Kinchit Dharmam, in Tamil">](https://www.youtube.com/watch?v=ElaFhqpijH0) | [<img src="https://i.ytimg.com/vi/HvDpKmCbpRA/mqdefault.jpg" width="200" alt="Rajalakshmee Sanjay">](https://www.youtube.com/watch?v=HvDpKmCbpRA) |
|---|---|
| **1** Kinchit Dharmam, in Tamil<br>8:47 · `ElaFhqpijH0` | **2** Rajalakshmee Sanjay<br>10:07 · `HvDpKmCbpRA` |

### For later, if the owner wants them

Bhaja mana Rama charana sukhadayi (Tulsidas), Paluke bangaramayena (Bhadrachala Ramadasu), Raghupati Raghava Raja Ram, Gummana kareyadire (Purandaradasa), Baro Krishnayya (Kanakadasa), Jaya Jagadisha Hare (Jayadeva), Madhurashtakam (Vallabhacharya), Adivo alladivo (Annamacharya), Narayana ninna namada smarane (Purandaradasa).

## Rules

1. Every song gets its words, with or without a video. The words come from a written source, named with its link. Never from a video or its captions.
2. Only songs old enough to be free to copy are written out. For a newer song, or one whose author is not known, show the title, the meaning in our own words and the videos, until that is settled. This holds now for Hari mhana, Ananta kalyana gunabhirama and Anjaneya veera.
3. Name the composer and the tradition. Many of these songs are by Haridasas and other saints outside the Srivaishnava line; Bhaja Govindam is by Shankaracharya. The Srivaishnava chants stand in a group of their own.
4. Meanings are in our own words, marked as written by AI and not checked by a scholar.
5. If a singer or channel asks for a video to be taken off, take it off.

## Steps

- [x] M.S. Subbulakshmi's recording is chosen wherever there is one
- [ ] The owner picks the videos of the other songs, and says which Sriman Narayana is meant
- [ ] Sample: Jagadoddharana, with its words, meaning and videos, shown to the owner
- [ ] Typing over a link, and into a blank field: a good one, a wrong one, one that may not be embedded, back to the site's video, and after the page is opened again (all tried but the one that may not be embedded)
- [ ] The other songs (words written out or linked for all but 8, for which no written source was found: Pavamana jagada prana, Eshtu sahasavantha, Mangal murati Marut nandan, Anjaneya veera Hanumantha, Rama Lakshmana Janaki, Ananta Kalyana, Sriman Narayana hari, Hari mhana; words taken only from karnatik.com or read by eye from TTD's Telugu books want proofreading)
- [x] The Srivaishnava chants
- [ ] Looked at in Chrome and Safari, light and dark, on a phone and a computer
- [ ] The owner says yes to publishing
