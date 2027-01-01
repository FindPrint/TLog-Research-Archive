# S115-C2 — Quelle référence critique pour un moment de retour ?
Extension analytique déclarée après le pont C, avant calcul C2. Ne pas confondre dimension spatiale, dimension spectrale et dimension estimée des séries. Pour le noyau P(0,t)∝t^{-D/a}e^{-λt}, introduire l'échelle physique minimale t0>0 et r=λ t0. Le moment réduit d'ordre p est
```
I_p(r)=∫_1^∞ u^{p−D/a} e^{−r u} du.
```
Posons B=p+1−D/a. Par changement v=ru, I_p(r)=r^{-B}Γ(B,r) (intégrale bien définie pour r>0 même si B≤0). Quand r↓0 :
- B>0, I_p∼Γ(B)r^{-B} ;
- B=0, I_p=E1(r)=−ln r−γ+o(1) ;
- B<0, I_p→−1/B par convergence dominée.
La dimension marginale est donc D_c=a(p+1). Diffusion ordinaire a=2 : p=0 donne 2, p=1 donne 4, p=2 donne 6. En transport fractionnaire, p=1 donne a×2, donc 1,2,3,4 pour a=.5,1,1.5,2. Ce témoin précise les conditions d'apparition de la référence 4 : elle appartient à une observable particulière (premier moment local, diffusion ordinaire), elle ne mesure pas universellement la stabilité. Au point D=4, p=1, a=2, TLog à référence 4 est nul alors que le moment croît logarithmiquement avec le temps de retour. Les deux mécanismes ne sont pas équivalents. La normalisation réduit la dimension du moment ; ne pas interpréter I comme énergie, capacité ou prédiction physique générale.
 
Banc numérique fixé : D1..10, a=.5,1,1.5,2, p=0,1,2, r=10^-1,10^-2,...,10^-7. Quadrature en y=ln u jusqu'à r exp(y)=100, contrôlée sur demi-ligne positive par forme incomplète Gamma pour B>0 et E1 pour B=0; pour B<0 monotonie et borne 1/|B|. Rapporter les erreurs asymptotiques, pas de calibration aux données. S104 avait illustré des seuils 2/4/6 pour différentes observables ; ici leur transport fractionnaire, temps de retour et dimension spectrale sont reliés explicitement par l'identité.
