# Additive refinement of independently authored draft after a second original-source omission pass.
import pathlib
p=pathlib.Path(__file__).parent
s=(p/'build_v3.py').read_text(encoding='utf-8-sig')
s=s.replace("'29b:5':['מיתיבי','ומאי ניהו']", "'29b:5':['מיתיבי','ומאי ניהו','דוקרי שפוד']")
s=s.replace("'30a:5':['מתני׳']", "'30a:5':['מתני׳','מי השוחט','ומי הזורק','מי מדשן מזבח','מי מדשן את המנורה','מי מעלה אברים']")
s=s.replace("'30a:6':['הראש']", "'30a:6':['הראש','ושתי הידים','העוקץ','החזה','ושתי דפנות','הקרביים','והסולת','והחביתין','והיין']")
s=s.replace("'30a:9':['אמר להן','והרי לשכת','ארבע לשכות']", "'30a:9':['אמר להן','והרי לשכת','ארבע לשכות','אחת לשכת הטלאים','ואחת לשכת החותמות','ואחת לשכת בית המוקד','ואחת לשכה שעושין']")
s=s.replace("voices('29b:5','anonymous objection quoting a baraita|anonymous explanatory answer')", "voices('29b:5','anonymous objection quoting a baraita|anonymous question|anonymous explanatory answer')")
s=s.replace("('29b:5',1):'The described", "('29b:5',2):'The described")
s=s.replace("for ref,ii in [('29b:6'", "for ref,ii in [('29b:5',(1,)),('29b:6'")
s=s.replace("E=[", "E=[(('29b:5',2),('29b:5',1),'answer'),")
# Coverage states will be assigned by the subsequent actual reconciliation/validation pass.
exec(compile(s,str(p/'build_v3.py'), 'exec'))
