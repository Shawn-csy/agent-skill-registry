from layers import ArtBook
from backgrounds import apply,Brief
b=ArtBook('TypeStudy','study',['163B40','AA481D'],'g')
b.page('FFF8EB','先看標題，再讀副標。兩者可分別編輯。')
b.label('TYPE STUDY',40,34,13,'AA481D')
b.t('Room to read',34,140,83,'163B40','i')
b.t('留一點空白，讓標題先說話。',42,292,30,'163B40','h')
b.page('FFFFFF','比較兩個字級，檢查主標和內文的閱讀順序。',(909,492,'163B40'))
apply(b,Brief('light'),colors=('FFF8EB','F4E5CF'),angle=30)
b.t('Hierarchy',35,67,70,'163B40','g')
b.t('先看哪一句？',41,213,36,'AA481D','h')
b.t('縮小畫面，檢查視線是否先落在主要訊息。',42,310,21,'163B40')
b.save()
