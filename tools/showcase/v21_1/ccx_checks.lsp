;;; ccx_checks.lsp (v21.1) - mass table, mirrored-schedule check, clearance sweep, STEP
;;; export and the data exports for the flight simulation and the cloud render package.
;;; Loaded by cyclocopter_v21_1.lsp. All data functions return tagged lists ("ok" ...)
;;; so that a bare nil means "aborted" (AutoLISP swallows errors after (command)).
;;; No stills, layout or animation here: rendering is done from the exported meshes.

;;; ------------------------------ mass ---------------------------------------
(defun ccx:module-mass (/ geo pur)
  ;; module geometric mass from the recorded v21.1 volumes x v21.1 densities (+ purchased), per module
  (setq geo 0.0)
  (foreach p *ccx-parts* (if (= (cadddr p) "module") (setq geo (+ geo (* (caddr p) (cdr (assoc (cadr p) C211_RHO)) 1e-6)))))
  (setq pur (apply '+ (mapcar 'cadr C211_PURCHASED)))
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
                            (cons "max_thrust_N" (* 4.0 CCX_T_RATED)) (cons "margin_T_over_W" (ccx:round (/ (* 4.0 CCX_T_RATED) w) 3))
                            (cons "shaft_power_hover_W_4modules" (ccx:round (* 4.0 (ccx:shaft-power rpm)) 0))))))
(defun ccx:part-tag (nm / i) ; "FL:BRACKET_3" -> "BRACKET", "AF:BEAM_IN_L" -> "BEAM_IN", "AF:XBEAM_L0" -> "XBEAM"
  (setq i (vl-string-search ":" nm)) (if i (setq nm (substr nm (+ i 2))))
  (cond ((wcmatch nm "BRACKET_*") "BRACKET") ((wcmatch nm "BEAM_IN_*") "BEAM_IN") ((wcmatch nm "BEAM_OUT_*") "BEAM_OUT")
        ((wcmatch nm "XBEAM_*") "XBEAM") ((wcmatch nm "LEG_*") "LEG") ((wcmatch nm "SKID_*") "SKID") ((wcmatch nm "FOOT_*") "FOOT")
        ((wcmatch nm "TUBE_FUSE_*") "TUBE_FUSE") ((wcmatch nm "POST_*") "POST") (T nm)))
(defun ccx:write-mass-csv (path / r f dz)
  (setq r (cdr (ccx:mass)) dz (getvar "DIMZIN")) (setvar "DIMZIN" 0)   ; cdr drops the "ok" tag
  (setq f (open path "w"))
  (write-line "item,mass_g,count,material_or_basis,group" f)
  (write-line (strcat "Cyclorotor_module_v21_1," (rtos (caddr (cdr (assoc "module_g" r))) 2 1) ",4,v21.1 CAD volumes x densities + "
                      (rtos (apply (quote +) (mapcar (quote cadr) C211_PURCHASED)) 2 1) " g purchased,modules") f)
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
  (setq C211_ECC_ANG ecc)
  (repeat 360
    (setq st (c211:blade-state (ccx:rad k) 0) p (cadr st) pitch (ccx:deg (cadddr st)) az (ccx:body-az key p))
    (setq out (cons (list (ccx:round az 1) (ccx:round pitch 2)) out))
    (if (> pitch mx) (setq mx pitch azmx az)) (if (< pitch mn) (setq mn pitch azmn az))
    (setq k (1+ k)))
  (setq C211_ECC_ANG 0.0)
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
;; step, so the pair loops are pure LISP; vla-CheckInterference runs only for overlapping boxes (c211:hit).
(defun ccx:bbrec (o / a b) (vla-GetBoundingBox o 'a 'b) (list (vlax-safearray->list a) (vlax-safearray->list b)))
(defun ccx:bbo* (ba bb)
  (and (< (car (car ba)) (car (cadr bb))) (> (car (cadr ba)) (car (car bb)))
       (< (cadr (car ba)) (cadr (cadr bb))) (> (cadr (cadr ba)) (cadr (car bb)))
       (< (caddr (car ba)) (caddr (cadr bb))) (> (caddr (cadr ba)) (caddr (car bb)))))
(defun ccx:hit* (a b) (and (ccx:bbo* (nth 4 a) (nth 4 b)) (c211:hit (car a) (car b))))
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
  ;; copy the v21.1 solids (77 rev 4, 79 rev 5) now at the origin into the four module positions -> check records
  (foreach mdef CCX_MODS
    (setq k (car mdef) m (ccx:mmul body (ccx:mod-M k)))
    (foreach r *c211-objs*
      (setq cp (vla-Copy (car r)))
      (vla-TransformBy cp (ccx:tm m))
      (setq out (cons (list cp (cadr r) (cadddr r) k (ccx:bbrec cp)) out))))
  out)
(defun ccx:count+ (key) (setq *ccx-np* (subst (cons key (1+ (cdr (assoc key *ccx-np*)))) (assoc key *ccx-np*) *ccx-np*)))
(defun ccx:check (stp eccs / body af hits ang ecc mods a b t0)
  ;; Rotor moving parts vs airframe / gear (incl. cables, brackets, ESCs) and vs the other three modules
  ;; (all their parts), at every rotor angle step and eccentric angle; plus one static pass of each module's
  ;; fixed parts vs the airframe. Geometry = the v21.1 solids rebuilt by c211:build at each step and copied
  ;; into the four placements; detector = c211:hit (vla-CheckInterference) as in the module verification.
  (setq t0 (getvar "DATE") body (car *ccx-state*) af (ccx:airframe-solids)
        *ccx-np* '(("rotor_moving-airframe" . 0) ("rotor_moving-other_rotor" . 0) ("module_fixed-airframe" . 0)))
  (foreach ecc eccs
    (setq ang 0.0)
    (while (< ang 360.0)
      (setq C211_ECC_ANG ecc)
      (c211:build (ccx:rad ang))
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
  (c211:clear '(lambda (r) T))
  (foreach b af (vla-Delete (car b)))
  (setq C211_ECC_ANG 0.0)
  (list "ok" (cons "hits" (reverse hits)) (cons "pairs_tested" *ccx-np*) (cons "airframe_solids" (length af))
        (cons "steps" (list stp eccs)) (cons "seconds" (* 86400.0 (- (getvar "DATE") t0)))))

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
  (setq r (c211:stepout path) n (length all))
  (foreach e all (vla-Delete e))
  (foreach rr *ccx-refs* (vla-put-Visible (car rr) :vlax-true))
  (list "ok" (cons "solids_exported" n) (cons "file" r)))

;;; ------------------------------ exports for the flight simulation and the render ---
;;; All files go to cad/cyclocopter_v21_1_export/ (CSV, mm / g / kg/m3, unit-density
;;; second moments in mm^5 about the origin of the stated frame, as AutoCAD reports them):
;;;   massprops.csv  every module solid in the MODULE frame + every airframe solid in the BODY frame
;;;   refs.csv       every block reference: key, part, block, 3x4 home matrix (body frame), explode vector
;;;   constants.csv  layout and design-point constants used by the simulation / render
;;;   kin.csv        c211:blade-state table (validation of the Python four-bar port)
;;;   meshes/        one binary STL per (block, material), shifted by +CCX_MESH_OFFSET, + manifest.csv
(setq CCX_MESH_OFFSET 2000.0)   ; STLOUT needs the positive octant; the render subtracts this
(defun ccx:num (x) (rtos (float x) 2 6))
(defun ccx:join (lst / s) (setq s nil) (foreach x lst (setq s (if s (strcat s "," x) x))) (if s s ""))
(defun ccx:props-row (group key part mat rho moving pr / v)
  ;; pr = (volume centroid moments products), rho kg/m3; mass_g = V mm3 x rho x 1e-6
  (setq v (car pr))
  (ccx:join (append (list group key part mat (ccx:num rho) (ccx:num (* v rho 1e-6)) (ccx:num v))
                    (mapcar 'ccx:num (cadr pr)) (mapcar 'ccx:num (caddr pr)) (mapcar 'ccx:num (cadddr pr))
                    (list (if moving "1" "0")))))
(defun ccx:af-density (name matkey vol / tag)
  ;; kg/m3 of an airframe reference's solids: material density, or the catalogue mass spread over the block volume
  (setq tag (ccx:part-tag name))
  (cond ((assoc matkey CCX_RHO_AF) (cdr (assoc matkey CCX_RHO_AF)))
        ((= matkey "LIPO") (/ (* (cdr (assoc "BATTERY" CCX_ITEM_G)) 1e6) vol))
        ((and (= matkey "PCB") (assoc tag CCX_ITEM_G)) (/ (* (cdr (assoc tag CCX_ITEM_G)) 1e6) vol))
        (T 0.0)))
(defun ccx:export-massprops (path / f st n rho ents nm hit)
  (setq st *ccx-state* f (open path "w") n 0)
  (write-line "group,key,part,material,density_kg_m3,mass_g,volume_mm3,cx,cy,cz,Ixx,Iyy,Izz,Pxy,Pyz,Pzx,moving" f)
  ;; module solids, module frame (rotor 0, eccentric 0), densities as c211:mass uses them
  (foreach r *ccx-modprops*
    (write-line (ccx:props-row "MODULE" "" (car r) (cadr r) (caddr r) (cadddr r) (cddddr r)) f) (setq n (1+ n)))
  (foreach p C211_PURCHASED
    (write-line (ccx:join (list "MODULE_PURCHASED" "" (car p) "PURCHASED" "0" (ccx:num (cadr p)) "0" "0" "0" "0" "0" "0" "0" "0" "0" "0" "0")) f))
  ;; airframe solids in the BODY frame: pose the body at the origin, explode copies, measure, delete
  (ccx:pose (ccx:ident) (cadr st) (caddr st) nil 0.0)
  (foreach r *ccx-refs*
    (if (and (/= (cadr r) "WORLD") (/= (caddr r) "ARROW") (or (= (cadr r) "AF") (nth 4 r)))
      (progn
        (setq nm (strcat (cadr r) ":" (caddr r)) hit (assoc nm *ccx-parts*)
              rho (if hit (ccx:af-density nm (cadr hit) (caddr hit)) 0.0)
              ents (vl-catch-all-apply '(lambda () (vlax-safearray->list (vlax-variant-value (vla-Explode (car r)))))))
        (if (not (vl-catch-all-error-p ents))
          (foreach e ents
            (if (= (vla-get-ObjectName e) "AcDb3dSolid")
              (progn (write-line (ccx:props-row "AIRFRAME" (cadr r) (caddr r) (if hit (cadr hit) "") rho nil (ccx:solid-props e)) f)
                     (setq n (1+ n))))
            (vla-Delete e))))))
  (ccx:pose (car st) (cadr st) (caddr st) (cadddr st) (nth 4 st))
  (close f)
  (list path n))
(defun ccx:m34 (m) (mapcar 'ccx:num (append (car m) (cadr m) (caddr m))))
(defun ccx:export-refs (path / f n)
  (setq f (open path "w") n 0)
  (write-line "key,part,block,layer,m00,m01,m02,m03,m10,m11,m12,m13,m20,m21,m22,m23,dvx,dvy,dvz" f)
  (foreach r (reverse *ccx-refs*)
    (write-line (ccx:join (append (list (cadr r) (caddr r) (vla-get-Name (car r)) (vla-get-Layer (car r)))
                                  (ccx:m34 (nth 3 r)) (if (nth 4 r) (mapcar 'ccx:num (nth 4 r)) (list "" "" ""))))
                f)
    (setq n (1+ n)))
  ;; module placement matrices (module frame -> body frame) and spin axes (in the dv columns)
  (foreach m CCX_MODS
    (write-line (ccx:join (append (list (car m) "MODULE_M" "" "") (ccx:m34 (ccx:mod-M (car m))) (mapcar 'ccx:num (ccx:spin-axis (car m))))) f))
  (close f)
  (list path n))
(defun ccx:export-constants (path / f)
  (setq f (open path "w"))
  (write-line "name,value" f)
  (foreach kv (list (cons "XF" CCX_XF) (cons "YC" CCX_YC) (cons "ZMID" CCX_ZMID) (cons "ZBEAM" CCX_ZBEAM) (cons "GROUND" CCX_GROUND)
                    (cons "THRUST_OFFSET_deg" CCX_THRUST_OFFSET) (cons "T_RATED_N" CCX_T_RATED) (cons "RPM_RATED" CCX_RPM_RATED)
                    (cons "P_SHAFT_RATED_W" CCX_P_RATED) (cons "MESH_OFFSET" CCX_MESH_OFFSET)
                    (cons "N" C211_N) (cons "R" C211_R) (cons "C" C211_C) (cons "SPAN" C211_SPAN) (cons "PIV" C211_PIV)
                    (cons "CRANK" C211_CRANK) (cons "ROD" C211_ROD) (cons "ECC" C211_ECC) (cons "SENSE" C211_SENSE)
                    (cons "ROD_PITCH" C211_ROD_PITCH) (cons "BLADE_GAP" C211_BLADE_GAP) (cons "STANDOFF_R" C211_STANDOFF_R)
                    (cons "ZLO" (ccx:zlo)) (cons "ZHI" (ccx:zhi)) (cons "YBEAM_IN" (ccx:ybeam-in)) (cons "YBEAM_OUT" (ccx:ybeam-out)))
    (write-line (strcat (car kv) "," (ccx:num (cdr kv))) f))
  (close f)
  (list path))
(defun ccx:range (a b d / out) (while (<= a (+ b 1e-9)) (setq out (cons a out) a (+ a d))) (reverse out))
(defun ccx:export-kin (path / f st n)
  ;; c211:blade-state for 5 eccentric angles x 72 rotor angles x 4 blades
  (setq f (open path "w") n 0)
  (write-line "ecc_deg,theta_deg,j,az,px,py,alpha,pitch,qx,qy" f)
  (foreach ecc '(0.0 37.5 90.0 180.0 270.0)
    (setq C211_ECC_ANG ecc)
    (foreach th (ccx:range 0.0 355.0 5.0)
      (foreach j '(0 1 2 3)
        (setq st (c211:blade-state (ccx:rad th) j))
        (write-line (ccx:join (append (list (ccx:num ecc) (ccx:num th) (itoa j) (ccx:num (car st)))
                                      (mapcar 'ccx:num (cadr st)) (list (ccx:num (caddr st)) (ccx:num (cadddr st)))
                                      (mapcar 'ccx:num (nth 4 st))))
                    f)
        (setq n (1+ n)))))
  (setq C211_ECC_ANG 0.0)
  (close f)
  (list path n))
(defun ccx:block-solids (bname / out)
  (vlax-for o (vla-Item (vla-get-Blocks (ccx:doc)) bname) (if (= (vla-get-ObjectName o) "AcDb3dSolid") (setq out (cons o out))))
  (reverse out))
(defun ccx:stlout (objs path / ss fd fr r)
  ;; binary STL of model-space objects (all in the positive octant); FACETRES 10 = finest tessellation
  (if (findfile path) (vl-file-delete path))
  (setq ss (ssadd))
  (foreach o objs (ssadd (vlax-vla-object->ename o) ss))
  (setq fd (getvar "FILEDIA") fr (getvar "FACETRES"))
  (setvar "FILEDIA" 0) (setvar "FACETRES" 10.0)
  (command "_.STLOUT" ss "" "_Y" path)
  (setq r (c211:cmd-clean))
  (setvar "FILEDIA" fd) (setvar "FACETRES" fr)
  (list path (if (findfile path) (vl-file-size path) 0) r))
(defun ccx:export-meshes (dir / f blocks mats objs arr copies res out nm i)
  ;; every CCX_ block used by the drone, split by material, copied to model space at +OFFSET, STLOUT, deleted
  (vl-mkdir dir)
  (foreach r *ccx-refs* (if (and (/= (caddr r) "ARROW") (/= (cadr r) "WORLD") (not (member (vla-get-Name (car r)) blocks)))
                          (setq blocks (cons (vla-get-Name (car r)) blocks))))
  (setq f (open (strcat dir "manifest.csv") "w"))
  (write-line "block,material,file,solids,bytes,cmdactive" f)
  (foreach b (reverse blocks)
    (setq mats nil)
    (foreach o (ccx:block-solids b) (if (not (member (vla-get-Material o) mats)) (setq mats (cons (vla-get-Material o) mats))))
    (foreach m (reverse mats)
      (setq objs (vl-remove-if-not '(lambda (o) (= (vla-get-Material o) m)) (ccx:block-solids b))
            arr (vlax-make-safearray vlax-vbObject (cons 0 (1- (length objs)))) i 0)
      (foreach o objs (vlax-safearray-put-element arr i o) (setq i (1+ i)))
      (setq copies (vlax-safearray->list (vlax-variant-value (vla-CopyObjects (ccx:doc) arr (ccx:ms)))))
      (foreach o copies (vla-Move o (vlax-3d-point '(0.0 0.0 0.0)) (vlax-3d-point (list CCX_MESH_OFFSET CCX_MESH_OFFSET CCX_MESH_OFFSET))))
      (setq nm (strcat b "__" m ".stl") res (ccx:stlout copies (strcat dir nm)))
      (foreach o copies (vla-Delete o))
      (write-line (ccx:join (list b m nm (itoa (length objs)) (itoa (cadr res)) (itoa (caddr res)))) f)
      (setq out (cons (list nm (cadr res)) out))))
  (close f)
  (list "ok" (cons "files" (length out)) (cons "bytes" (apply '+ (mapcar 'cadr out)))
        (cons "empty" (vl-remove-if '(lambda (x) (> (cadr x) 0)) out))))
(defun ccx:export-all (/ dir)
  (setq dir (strcat *ccx-root* "cad/cyclocopter_v21_1_export/"))
  (vl-mkdir dir)
  (list "ok"
        (cons "massprops" (ccx:stage 'ccx:export-massprops (list (strcat dir "massprops.csv"))))
        (cons "refs" (ccx:stage 'ccx:export-refs (list (strcat dir "refs.csv"))))
        (cons "constants" (ccx:stage 'ccx:export-constants (list (strcat dir "constants.csv"))))
        (cons "kin" (ccx:stage 'ccx:export-kin (list (strcat dir "kin.csv"))))))

;;; ------------------------------ commands -----------------------------------
(defun c:CCX_CHECK () (princ (vl-prin1-to-string (ccx:check 15.0 '(0.0 90.0 180.0 270.0)))) (princ))
(defun c:CCX_STEP () (princ (vl-prin1-to-string (ccx:step (strcat *ccx-root* "cad/cyclocopter_v21_1.stp")))) (princ))
(defun c:CCX_EXPORT () (princ (vl-prin1-to-string (ccx:export-all))) (princ))
