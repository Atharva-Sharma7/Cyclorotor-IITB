;;; ccx_checks.lsp - mass table, mirrored-schedule check, clearance sweep, layout,
;;; named views, stills and STEP export for the showcase drone. Loaded by
;;; cyclocopter_showcase.lsp. All data functions return tagged lists ("ok" ...)
;;; so that a bare nil means "aborted" (AutoLISP swallows errors after (command)).

;;; ------------------------------ mass ---------------------------------------
(defun ccx:module-mass (/ geo pur)
  ;; module geometric mass from the recorded v18 volumes x v18 densities (+ purchased), per module
  (setq geo 0.0)
  (foreach p *ccx-parts* (if (= (cadddr p) "module") (setq geo (+ geo (* (caddr p) (cdr (assoc (cadr p) C18_RHO)) 1e-6)))))
  (setq pur (apply '+ (mapcar 'cadr C18_PURCHASED)))
  (list geo pur (+ geo pur)))
(defun ccx:round (x n) (atof (rtos x 2 n)))
(defun ccx:mass (/ mm rows tbl key m hit grp struct elec batt add auw w tph rpm)
  ;; -> ("ok" rows totals hover)
  (setq mm (ccx:module-mass) struct 0.0 elec 0.0 batt 0.0)
  (foreach p *ccx-parts*
    (if (= (cadddr p) "airframe")
      (progn
        (setq key (cadr p)
              m (cond ((assoc key CCX_RHO_AF) (* (caddr p) (cdr (assoc key CCX_RHO_AF)) 1e-6))
                      ((= key "LIPO") (cdr (assoc "BATTERY" CCX_ITEM_G)))
                      ((= key "PCB") (cdr (assoc (ccx:part-tag (car p)) CCX_ITEM_G)))
                      (T 0.0)))
        (if (not m) (setq m 0.0))
        (setq grp (cond ((= key "LIPO") "battery") ((= key "PCB") "electronics") (T "structure")))
        (cond ((= grp "battery") (setq batt (+ batt m))) ((= grp "electronics") (setq elec (+ elec m))) (T (setq struct (+ struct m))))
        (setq key (ccx:part-tag (car p)))
        (if (setq hit (assoc key tbl))
          (setq tbl (subst (list key (+ (cadr hit) m) (1+ (caddr hit)) (cadddr hit) grp) hit tbl))
          (setq tbl (cons (list key m 1 (cadr p) grp) tbl))))))
  (setq add (apply '+ (mapcar 'cdr CCX_ADDERS)))
  (setq auw (+ (* 4.0 (caddr mm)) struct elec batt add) w (* auw 9.80665e-3) tph (/ w 4.0) rpm (ccx:rpm-for-thrust tph))
  (list "ok"
        (cons "module_g" (list (ccx:round (car mm) 1) (cadr mm) (ccx:round (caddr mm) 1)))
        (cons "airframe_rows" (mapcar '(lambda (r) (list (car r) (ccx:round (cadr r) 1) (caddr r) (cadddr r) (nth 4 r))) (vl-sort tbl '(lambda (a b) (> (cadr a) (cadr b))))))
        (cons "adders_g" CCX_ADDERS)
        (cons "totals_g" (list (cons "modules_x4" (ccx:round (* 4.0 (caddr mm)) 1)) (cons "airframe_structure" (ccx:round struct 1))
                               (cons "electronics" (ccx:round elec 1)) (cons "battery" (ccx:round batt 1)) (cons "adders" add) (cons "AUW" (ccx:round auw 1))))
        (cons "hover" (list (cons "weight_N" (ccx:round w 2)) (cons "thrust_per_module_N" (ccx:round tph 2)) (cons "rpm_per_module" (ccx:round rpm 0))
                            (cons "max_thrust_N" (* 4.0 CCX_T_MAX)) (cons "margin_T_over_W" (ccx:round (/ (* 4.0 CCX_T_MAX) w) 3))
                            (cons "aero_power_hover_W_4modules" (ccx:round (* 4.0 200.0 (expt (/ rpm CCX_T12_RPM) 3)) 0))))))
(defun ccx:part-tag (nm / i) ; "FL:BRACKET_3" -> "BRACKET", "AF:BEAM_IN_L" -> "BEAM_IN", "AF:XBEAM_L0" -> "XBEAM"
  (setq i (vl-string-search ":" nm)) (if i (setq nm (substr nm (+ i 2))))
  (cond ((wcmatch nm "BRACKET_*") "BRACKET") ((wcmatch nm "BEAM_IN_*") "BEAM_IN") ((wcmatch nm "BEAM_OUT_*") "BEAM_OUT")
        ((wcmatch nm "XBEAM_*") "XBEAM") ((wcmatch nm "LEG_*") "LEG") ((wcmatch nm "SKID_*") "SKID") ((wcmatch nm "FOOT_*") "FOOT")
        ((wcmatch nm "TUBE_FUSE_*") "TUBE_FUSE") (T nm)))
(defun ccx:write-mass-csv (path / r f dz)
  (setq r (cdr (ccx:mass)) dz (getvar "DIMZIN")) (setvar "DIMZIN" 0)   ; cdr drops the "ok" tag
  (setq f (open path "w"))
  (write-line "item,mass_g,count,material_or_basis,group" f)
  (write-line (strcat "Cyclorotor_module_v18," (rtos (caddr (cdr (assoc "module_g" r))) 2 1) ",4,v18 CAD volumes x densities + 37 g purchased,modules") f)
  (foreach row (cdr (assoc "airframe_rows" r)) (write-line (strcat (car row) "," (rtos (cadr row) 2 1) "," (itoa (caddr row)) "," (cadddr row) "," (nth 4 row)) f))
  (foreach a CCX_ADDERS (write-line (strcat (car a) "," (rtos (cdr a) 2 1) ",1,[HYP] adder,adders") f))
  (write-line "" f)
  (foreach tt (cdr (assoc "totals_g" r)) (write-line (strcat (car tt) "_g," (rtos (cdr tt) 2 1)) f))
  (foreach h (cdr (assoc "hover" r)) (write-line (strcat (car h) "," (rtos (cdr h) 2 2)) f))
  (close f) (setvar "DIMZIN" dz) path)

;;; ------------------------------ mirrored schedule check --------------------
(defun ccx:body-az (key p / pb) ; body azimuth (deg) of a module-frame point: 0 = above the axis (+Z), 90 = forward (+X)
  (setq pb (ccx:mpt (ccx:mod-M key) (list (car p) (cadr p) CCX_ZMID)))
  (ccx:deg (atan (- (car pb) (car (ccx:mod-C key))) (- (caddr pb) (caddr (ccx:mod-C key))))))
(defun ccx:schedule (key / ecc k st p pitch az mx mn azmx azmn out)
  ;; nose-out pitch of blade 1 vs BODY azimuth, from the module's own four-bar solve at its hover eccentric angle
  (setq ecc (ccx:ecc-for-thrust key 0.0) k 0 mx -1e9 mn 1e9)
  (setq C18_ECC_ANG ecc)
  (repeat 360
    (setq st (c18:blade-state (ccx:rad k) 0) p (cadr st) pitch (ccx:deg (cadddr st)) az (ccx:body-az key p))
    (setq out (cons (list (ccx:round az 1) (ccx:round pitch 2)) out))
    (if (> pitch mx) (setq mx pitch azmx az)) (if (< pitch mn) (setq mn pitch azmn az))
    (setq k (1+ k)))
  (setq C18_ECC_ANG 0.0)
  (list (cons "module" key) (cons "mirrored" (< (ccx:mod-sign key) 0)) (cons "spin_axis_body" (ccx:spin-axis key)) (cons "hover_ecc_deg" (ccx:round ecc 2))
        (cons "pitch_max" (ccx:round mx 2)) (cons "pitch_min" (ccx:round mn 2))
        (cons "body_az_at_max" (ccx:round azmx 1)) (cons "body_az_at_min" (ccx:round azmn 1)) (cons "table" (reverse out))))
(defun ccx:mirror-check (/ fl al fr ar tf ta maxdiff d a)
  ;; AL must be the mirror image of FL: pitch_AL(az) = pitch_FL(-az). Same for AR vs FR.
  (setq fl (ccx:schedule "FL") al (ccx:schedule "AL") fr (ccx:schedule "FR") ar (ccx:schedule "AR") maxdiff 0.0)
  (foreach pr (list (list fl al) (list fr ar))
    (setq tf (cdr (assoc "table" (car pr))) ta (cdr (assoc "table" (cadr pr))))
    (foreach row tf
      (setq a (- (car row)) a (if (<= a -180.0) (+ a 360.0) a))
      (if (setq d (assoc (ccx:round a 1) ta)) (setq maxdiff (max maxdiff (abs (- (cadr d) (cadr row))))))))
  (list "ok" (cons "max_abs_pitch_difference_deg_mirror_pairs" (ccx:round maxdiff 3))
        (mapcar '(lambda (s) (vl-remove-if '(lambda (x) (and (listp x) (equal (car x) "table"))) s)) (list fl fr al ar))))

;;; ------------------------------ clearance sweep ----------------------------
;; check records: (obj name moving key bbox) with bbox = ((xmin ymin zmin) (xmax ymax zmax)) cached once per
;; step, so the pair loops are pure LISP; vla-CheckInterference runs only for overlapping boxes (c18:hit).
(defun ccx:bbrec (o / a b) (vla-GetBoundingBox o 'a 'b) (list (vlax-safearray->list a) (vlax-safearray->list b)))
(defun ccx:bbo* (ba bb)
  (and (< (car (car ba)) (car (cadr bb))) (> (car (cadr ba)) (car (car bb)))
       (< (cadr (car ba)) (cadr (cadr bb))) (> (cadr (cadr ba)) (cadr (car bb)))
       (< (caddr (car ba)) (caddr (cadr bb))) (> (caddr (cadr ba)) (caddr (car bb)))))
(defun ccx:hit* (a b) (and (ccx:bbo* (nth 4 a) (nth 4 b)) (c18:hit (car a) (car b))))
(defun ccx:airframe-solids (/ out ents)
  ;; explode copies of every airframe / corner-part reference into model-space solids -> check records
  (foreach r *ccx-refs*
    (if (and (/= (cadr r) "WORLD") (/= (caddr r) "ARROW") (or (= (cadr r) "AF") (nth 4 r)))
      (progn (setq ents (vl-catch-all-apply '(lambda () (vlax-safearray->list (vlax-variant-value (vla-Explode (car r)))))))
             (if (not (vl-catch-all-error-p ents))
               (foreach e ents (if (= (vla-get-ObjectName e) "AcDb3dSolid")
                                 (setq out (cons (list e (strcat (cadr r) ":" (caddr r)) nil "AF" (ccx:bbrec e)) out)) (vla-Delete e)))))))
  out)
(defun ccx:place-module-copies (body / out k m cp)
  ;; copy the 51 v18 solids now at the origin into the four module positions -> check records
  (foreach mdef CCX_MODS
    (setq k (car mdef) m (ccx:mmul body (ccx:mod-M k)))
    (foreach r *c18-objs*
      (setq cp (vla-Copy (car r)))
      (vla-TransformBy cp (ccx:tm m))
      (setq out (cons (list cp (cadr r) (cadddr r) k (ccx:bbrec cp)) out))))
  out)
(defun ccx:count+ (key) (setq *ccx-np* (subst (cons key (1+ (cdr (assoc key *ccx-np*)))) (assoc key *ccx-np*) *ccx-np*)))
(defun ccx:check (stp eccs / body af hits ang ecc mods a b t0)
  ;; Rotor moving parts vs airframe / gear (incl. cables, brackets, ESCs) and vs the other three modules
  ;; (all their parts), at every rotor angle step and eccentric angle; plus one static pass of each module's
  ;; fixed parts vs the airframe. Geometry = the v18 solids rebuilt by c18:build at each step and copied
  ;; into the four placements; detector = c18:hit (vla-CheckInterference) as in the v18 verification.
  (setq t0 (getvar "DATE") body (car *ccx-state*) af (ccx:airframe-solids)
        *ccx-np* '(("rotor_moving-airframe" . 0) ("rotor_moving-other_rotor" . 0) ("module_fixed-airframe" . 0)))
  (foreach ecc eccs
    (setq ang 0.0)
    (while (< ang 360.0)
      (setq C18_ECC_ANG ecc)
      (c18:build (ccx:rad ang))
      (setq mods (ccx:place-module-copies body))
      (foreach a mods
        (if (caddr a)
          (progn
            (foreach b af (ccx:count+ "rotor_moving-airframe")
              (if (ccx:hit* a b) (setq hits (cons (list ecc ang (strcat (cadddr a) ":" (cadr a)) (cadr b)) hits))))
            (foreach b mods
              (if (/= (cadddr a) (cadddr b))
                (progn (ccx:count+ "rotor_moving-other_rotor")
                       (if (ccx:hit* a b) (setq hits (cons (list ecc ang (strcat (cadddr a) ":" (cadr a)) (strcat (cadddr b) ":" (cadr b))) hits)))))))
          (if (and (= ecc (car eccs)) (= ang 0.0))
            (foreach b af (ccx:count+ "module_fixed-airframe")
              (if (ccx:hit* a b) (setq hits (cons (list "static" ang (strcat (cadddr a) ":" (cadr a)) (cadr b)) hits)))))))
      (foreach a mods (vla-Delete (car a)))
      (setq ang (+ ang stp))))
  (c18:clear '(lambda (r) T))
  (foreach b af (vla-Delete (car b)))
  (setq C18_ECC_ANG 0.0)
  (list "ok" (cons "hits" (reverse hits)) (cons "pairs_tested" *ccx-np*) (cons "airframe_solids" (length af))
        (cons "steps" (list stp eccs)) (cons "seconds" (* 86400.0 (- (getvar "DATE") t0)))))

;;; ------------------------------ camera, views, stills ----------------------
(defun ccx:pt2 (x y) (vlax-make-variant (vlax-safearray-fill (vlax-make-safearray vlax-vbDouble '(0 . 1)) (list (float x) (float y)))))
(defun ccx:camera (target dir width / vp app)
  ;; model-space PARALLEL view through ActiveX: look from direction DIR at TARGET with the given view width (mm).
  ;; Re-assigning the ActiveViewport object re-enables a perspective projection left by ccx:dview,
  ;; so PERSPECTIVE is forced to 0 before and after (setvar works; DVIEW Off / -VIEW did not stick).
  (if (= (getvar "PERSPECTIVE") 1) (setvar "PERSPECTIVE" 0))
  (setq app (vlax-get-acad-object) vp (vla-get-ActiveViewport (ccx:doc)))
  (vla-put-Direction vp (vlax-3d-point (mapcar 'float dir)))
  (vla-put-Target vp (vlax-3d-point (mapcar 'float target)))
  (vla-put-Center vp (ccx:pt2 0.0 0.0))   ; Center is a 2D DCS point; (0,0) = the target
  (vla-put-Width vp (float width))
  (vla-put-Height vp (* (float width) (/ (float (cadr (getvar "SCREENSIZE"))) (float (car (getvar "SCREENSIZE"))))))
  (vla-put-ActiveViewport (ccx:doc) vp)
  (if (= (getvar "PERSPECTIVE") 1) (setvar "PERSPECTIVE" 0))
  T)
(defun ccx:named-view (name target dir width / v)
  (ccx:camera target dir width)
  (if (not (tblsearch "VIEW" name)) (setq v (vla-Add (vla-get-Views (ccx:doc)) name)) (setq v (vla-Item (vla-get-Views (ccx:doc)) name)))
  (vla-put-Direction v (vlax-3d-point (mapcar 'float dir))) (vla-put-Target v (vlax-3d-point (mapcar 'float target)))
  (vla-put-Width v (float width)) (vla-put-Height v (* (float width) 0.6)) (vl-catch-all-apply 'vla-put-Center (list v (ccx:pt2 0.0 0.0)))
  name)
(defun ccx:drone-centre () (ccx:mpt (car *ccx-state*) '(0.0 0.0 0.0)))
(defun ccx:fl-mech () ; body point of the FL module's mechanism end (lower spider / cranks), world coords
  (ccx:mpt (car *ccx-state*) (ccx:mpt (ccx:mod-M "FL") (list 0.0 0.0 -20.0))))
(setq CCX_VIEWS
  '(("CCX_ISO"    (1.0 -0.9 0.7)  1500.0 centre)
    ("CCX_FRONT"  (1.0 0.0 0.0)   1300.0 centre)
    ("CCX_SIDE"   (0.0 -1.0 0.0)  1000.0 centre)
    ("CCX_TOP"    (0.0 0.0 1.0)   1300.0 centre)
    ("CCX_MECH"   (0.6 -1.0 0.5)  330.0  mech)))
(defun ccx:setup-views (/ tgt)
  (vl-catch-all-apply 'setvar (list "PERSPECTIVE" 0))
  (foreach v CCX_VIEWS
    (setq tgt (if (= (cadddr v) 'mech) (ccx:fl-mech) (ccx:drone-centre)))
    (ccx:named-view (car v) tgt (cadr v) (caddr v)))
  (ccx:camera (ccx:drone-centre) '(1.0 -0.9 0.7) 1500.0)
  (mapcar 'car CCX_VIEWS))
(defun ccx:display-setup ()
  ;; Realistic style, photometric sun + sky background, no UI clutter in PNGOUT frames
  (setvar "NAVVCUBEDISPLAY" 0) (setvar "NAVBARDISPLAY" 0)
  (command "_.UCSICON" "_OFF") (command "_.VSCURRENT" "_R")
  (vl-catch-all-apply 'setvar (list "LIGHTINGUNITS" 2))
  (vl-catch-all-apply 'setvar (list "SUNSTATUS" 1))
  (vl-catch-all-apply 'setvar (list "SKYSTATUS" 2))
  (vl-catch-all-apply 'setvar (list "SHADOWPLANELOCATION" 0.0))
  (vl-catch-all-apply 'setvar (list "VSSHADOWS" 0))
  (c18:cmd-clean))
(setq CCX_STILL_NAMES '(("CCX_ISO" . "iso_hero") ("CCX_FRONT" . "front") ("CCX_SIDE" . "side") ("CCX_TOP" . "top") ("CCX_MECH" . "mechanism")))
(defun ccx:stills (dir / out st0)
  ;; iso hero, front, side, top, mechanism close-up, exploded iso -> PNG files (viewport PNGOUT, parallel projection)
  (setq st0 *ccx-state*)
  (vl-catch-all-apply 'setvar (list "PERSPECTIVE" 0))
  (foreach v CCX_VIEWS
    (ccx:camera (if (= (cadddr v) 'mech) (ccx:fl-mech) (ccx:drone-centre)) (cadr v) (caddr v))
    (setq out (cons (c18:pngout (strcat dir (cdr (assoc (car v) CCX_STILL_NAMES)) ".png")) out)))
  (ccx:pose (car st0) (cadr st0) (caddr st0) nil 1.0)
  (ccx:camera (ccx:drone-centre) '(1.0 -0.9 0.7) 2600.0)
  (setq out (cons (c18:pngout (strcat dir "exploded.png")) out))
  (ccx:pose (car st0) (cadr st0) (caddr st0) (cadddr st0) 0.0)
  (ccx:camera (ccx:drone-centre) '(1.0 -0.9 0.7) 1500.0)
  (list "ok" (reverse out)))

;;; ------------------------------ SHOWCASE layout ----------------------------
(defun ccx:pvp (ps cx cy w h dir tgt vw / vp)
  (setq vp (vla-AddPViewport ps (vlax-3d-point (list cx cy 0.0)) w h))
  (vla-put-Direction vp (vlax-3d-point (mapcar 'float dir)))
  (vla-put-Target vp (vlax-3d-point (mapcar 'float tgt)))
  (vla-put-ViewportOn vp :vlax-true)
  (vla-Display vp :vlax-true)
  (vla-put-CustomScale vp (/ h (* vw (/ h w))))
  (vl-catch-all-apply 'vla-put-ShadePlot (list vp 3))   ; acShadePlotRendered-like: shaded plot
  vp)
(defun ccx:layout (team / doc lay ps pw ph x0 y0 W H hero tbl rows r c mass tx vps vp)
  (setq doc (ccx:doc))
  (if (not (vl-catch-all-error-p (vl-catch-all-apply 'vla-Item (list (vla-get-Layouts doc) "SHOWCASE"))))
    (vla-Delete (vla-Item (vla-get-Layouts doc) "SHOWCASE")))
  (setq lay (vla-Add (vla-get-Layouts doc) "SHOWCASE"))
  (vl-catch-all-apply 'vla-put-ConfigName (list lay "DWG To PDF.pc3"))
  (vl-catch-all-apply 'vla-put-CanonicalMediaName (list lay "ISO_full_bleed_A2_(594.00_x_420.00_MM)"))
  (vl-catch-all-apply 'vla-put-PaperUnits (list lay 1))
  (vla-put-ActiveLayout doc lay)
  (setq ps (vla-get-PaperSpace doc))
  (vla-GetPaperSize lay 'pw 'ph)
  (if (< pw ph) (progn (vl-catch-all-apply 'vla-put-PlotRotation (list lay 1)) (setq x0 pw pw ph ph x0)))
  (setq x0 0.0 y0 0.0 W pw H ph)
  ;; hero (iso) top-left, three orthos right column, table + numbers bottom-left, title strip bottom
  (setq vps (list
    (ccx:pvp ps (+ x0 (* 0.30 W)) (+ y0 (* 0.63 H)) (* 0.56 W) (* 0.54 H) '(1.0 -0.9 0.7) (ccx:drone-centre) 1700.0)
    (ccx:pvp ps (+ x0 (* 0.79 W)) (+ y0 (* 0.84 H)) (* 0.36 W) (* 0.24 H) '(0.0 0.0 1.0) (ccx:drone-centre) 1500.0)
    (ccx:pvp ps (+ x0 (* 0.79 W)) (+ y0 (* 0.58 H)) (* 0.36 W) (* 0.24 H) '(1.0 0.0 0.0) (ccx:drone-centre) 1500.0)
    (ccx:pvp ps (+ x0 (* 0.79 W)) (+ y0 (* 0.32 H)) (* 0.36 W) (* 0.24 H) '(0.0 -1.0 0.0) (ccx:drone-centre) 1100.0)))
  (foreach cap (list (list "ISO - kinematic visualisation / packaging study, not a flight simulation" 0.04 0.345)
                     (list "TOP" 0.62 0.71) (list "FRONT" 0.62 0.45) (list "SIDE (port)" 0.62 0.19))
    (setq tx (vla-AddMText ps (vlax-3d-point (list (+ x0 (* (cadr cap) W)) (+ y0 (* (caddr cap) H)) 0.0)) (* 0.5 W) (car cap)))
    (vla-put-Height tx 4.0))
  ;; part and mass table from the CAD
  (setq mass (cdr (ccx:mass)) rows (cdr (assoc "airframe_rows" mass)))   ; cdr drops the "ok" tag
  (setq tbl (vla-AddTable ps (vlax-3d-point (list (+ x0 (* 0.03 W)) (+ y0 (* 0.31 H)) 0.0)) (+ 4 (length rows) (length CCX_ADDERS) 2) 4 5.5 (* 0.125 W)))
  (vla-SetText tbl 0 0 "Parts and mass [CALC from CAD volumes; electronics = catalogue class, UNVERIFIED]")
  (vla-SetText tbl 1 0 "Item") (vla-SetText tbl 1 1 "Mass (g)") (vla-SetText tbl 1 2 "Qty") (vla-SetText tbl 1 3 "Basis")
  (vla-SetText tbl 2 0 "Cyclorotor module v18") (vla-SetText tbl 2 1 (rtos (caddr (cdr (assoc "module_g" mass))) 2 1)) (vla-SetText tbl 2 2 "4") (vla-SetText tbl 2 3 "v18 CAD + 37 g purchased")
  (setq r 3)
  (foreach row rows (vla-SetText tbl r 0 (car row)) (vla-SetText tbl r 1 (rtos (cadr row) 2 1)) (vla-SetText tbl r 2 (itoa (caddr row))) (vla-SetText tbl r 3 (cadddr row)) (setq r (1+ r)))
  (foreach a CCX_ADDERS (vla-SetText tbl r 0 (car a)) (vla-SetText tbl r 1 (rtos (cdr a) 2 1)) (vla-SetText tbl r 2 "1") (vla-SetText tbl r 3 "[HYP] adder") (setq r (1+ r)))
  (vla-SetText tbl r 0 "ALL-UP WEIGHT") (vla-SetText tbl r 1 (rtos (cdr (assoc "AUW" (cdr (assoc "totals_g" mass)))) 2 1)) (vla-SetText tbl r 3 "4 x module + airframe + battery")
  (setq r (1+ r))
  (vla-SetText tbl r 0 "Hover thrust per module / rpm / margin vs 4 x 12 N")
  (vla-SetText tbl r 1 (strcat (rtos (cdr (assoc "thrust_per_module_N" (cdr (assoc "hover" mass)))) 2 2) " N"))
  (vla-SetText tbl r 2 (rtos (cdr (assoc "rpm_per_module" (cdr (assoc "hover" mass)))) 2 0))
  (vla-SetText tbl r 3 (strcat "T/W " (rtos (cdr (assoc "margin_T_over_W" (cdr (assoc "hover" mass)))) 2 2) " [CALC, T ~ rpm^2, 12 N at 2290 rpm]"))
  ;; key numbers
  (setq tx (vla-AddMText ps (vlax-3d-point (list (+ x0 (* 0.03 W)) (+ y0 (* 0.095 H)) 0.0)) (* 0.56 W)
    (strcat "Module (v18): 12 N rated at ~2290 rpm [CFD-scaled], 458.8 g, T/W 2.67.  Quad: 4 modules, rotor axes along Y, "
            "thrust vectored by servo-rotated eccentric (thrust ~ along the eccentric direction, CFD offset -0.7 deg).  "
            "AUW " (rtos (cdr (assoc "AUW" (cdr (assoc "totals_g" mass)))) 2 0) " g; hover "
            (rtos (cdr (assoc "thrust_per_module_N" (cdr (assoc "hover" mass)))) 2 1) " N per module at ~"
            (rtos (cdr (assoc "rpm_per_module" (cdr (assoc "hover" mass)))) 2 0) " rpm; margin "
            (rtos (cdr (assoc "margin_T_over_W" (cdr (assoc "hover" mass)))) 2 2) " x.  Battery and motor UNVERIFIED (risk R2).")))
  (vla-put-Height tx 4.2)
  ;; title block strip
  (vla-AddLine ps (vlax-3d-point (list x0 (+ y0 (* 0.07 H)) 0.0)) (vlax-3d-point (list (+ x0 W) (+ y0 (* 0.07 H)) 0.0)))
  (setq tx (vla-AddMText ps (vlax-3d-point (list (+ x0 (* 0.03 W)) (+ y0 (* 0.055 H)) 0.0)) (* 0.9 W)
    (strcat "CycloProp - Team " team "   |   Quad-cyclocopter showcase (presentation piece; competition deliverable = single module v18)   |   "
            "IIT Bombay PUSHPAK Grand Challenge 2026   |   cyclocopter_showcase.lsp   |   " (menucmd "M=$(edtime,$(getvar,date),YYYY-MO-DD)"))))
  (vla-put-Height tx 5.0)
  (vla-put-ActiveLayout doc (vla-Item (vla-get-Layouts doc) "Model"))
  (list "ok" (cons "paper" (list pw ph)) (cons "viewports" (length vps)) (cons "table_rows" r)))

;;; ------------------------------ STEP export (blocks -> solids) --------------
(defun ccx:step (path / ents all ss n r)
  ;; STEPOUT ignores block references, so export from exploded copies of every reference
  ;; (nested blocks are not used), then delete the copies. Arrows and ground excluded.
  (ccx:layer "CCX_STEP_TMP" 7)
  (foreach rr *ccx-refs*
    (if (and (/= (cadr rr) "WORLD") (/= (caddr rr) "ARROW"))
      (progn (setq ents (vl-catch-all-apply '(lambda () (vlax-safearray->list (vlax-variant-value (vla-Explode (car rr)))))))
             (if (not (vl-catch-all-error-p ents))
               (foreach e ents (if (= (vla-get-ObjectName e) "AcDb3dSolid") (progn (vla-put-Layer e "CCX_STEP_TMP") (setq all (cons e all))) (vla-Delete e)))))))
  ;; hide everything else so that the whole-drawing export contains only the solids
  (foreach rr *ccx-refs* (vla-put-Visible (car rr) :vlax-false))
  (setq r (c18:stepout path) n (length all))
  (foreach e all (vla-Delete e))
  (foreach rr *ccx-refs* (vla-put-Visible (car rr) :vlax-true))
  (list "ok" (cons "solids_exported" n) (cons "file" r)))

;;; ------------------------------ commands -----------------------------------
(defun c:CCX_CHECK () (princ (vl-prin1-to-string (ccx:check 15.0 '(0.0 90.0 180.0 270.0)))) (princ))
(defun c:CCX_LAYOUT (/ s) (setq s (getstring T "\nTeam name <...>: ")) (princ (vl-prin1-to-string (ccx:layout (if (= s "") "..." s)))) (princ))
(defun c:CCX_STILLS () (princ (vl-prin1-to-string (ccx:stills (strcat *ccx-root* "docs/research/figures/showcase/")))) (princ))
(defun c:CCX_STEP () (princ (vl-prin1-to-string (ccx:step (strcat *ccx-root* "cad/cyclocopter_showcase.stp")))) (princ))
