# Disable debuginfo as it causes issues with bundled gems that build libraries
%global debug_package %{nil}

# Install steps needed in %post which are identical to each cluster
%define install_cluster_files() \
install -Dpm644 %{_datadir}/ondemand-vub/%1/ood/profile %{_sysconfdir}/ood/profile ; \
install -Dpm644 %{_datadir}/ondemand-vub/%1/locales/en.yml %{_sysconfdir}/ood/config/locales/en.yml ; \
install -Dpm644 %{_datadir}/ondemand-vub/%1/html/custom_styles.css %{_localstatedir}/www/ood/public/custom_styles.css ; \
install -Dpm644 %{_datadir}/ondemand-vub/%1/ondemand.d/general_options.yml %{_sysconfdir}/ood/config/ondemand.d/general_options.yml

Summary: Scripts, customizations and tools for Open OnDemand
Name: ondemand-vub
Version: 2.75
Release: 1
BuildArch: noarch
License: GPL
Group: Applications/System
Source: %{name}-%{version}.tar.gz
BuildRoot: %{_tmppath}/%{name}-%{version}-%{release}-buildroot

Requires: ondemand

# Disable automatic dependencies as it causes issues with bundled gems and
# node.js packages used in the apps
AutoReqProv: no

%description
Scripts, customizations and tools for Open OnDemand as used at the VUB.

%package hydra
Summary: ondemand-vub for Hydra
Requires: ondemand-vub = %{version}-%{release}
Conflicts: ondemand-vub-sofia
%description hydra
Open OnDemand customizations for Hydra

%package sofia
Summary: ondemand-vub for sofia
Requires: ondemand-vub = %{version}-%{release}
Conflicts: ondemand-vub-hydra
%description sofia
Open OnDemand customizations for sofia

%package spe
Summary: ondemand-vub for SPE
Requires: ondemand-vub = %{version}-%{release}
Conflicts: ondemand-vub-spe
%description spe
Open OnDemand customizations for SPE

%prep
%setup -q

%build

%install
%{__mkdir_p} %{buildroot}%{_sysconfdir}/ood/config/apps/dashboard/initializers
%{__install} -pm644 ood.rb %{buildroot}%{_sysconfdir}/ood/config/apps/dashboard/initializers/

%{__mkdir_p} %{buildroot}%{_sysconfdir}/ood/config/apps/myjobs
%{__cp} -pr templates %{buildroot}%{_sysconfdir}/ood/config/apps/myjobs/

%{__mkdir_p} %{buildroot}%{_localstatedir}/www/ood/public
find html -maxdepth 1 -type f ! -name '*_hydra' ! -name '*_sofia' ! -name '*_spe' \
    -exec %{__install} -pm644 {} %{buildroot}%{_localstatedir}/www/ood/public/ \;

%{__mkdir_p} %{buildroot}%{_localstatedir}/www/ood/apps/sys
%{__cp} -pr apps/* %{buildroot}%{_localstatedir}/www/ood/apps/sys/

%{__mkdir_p} %{buildroot}%{_sysconfdir}/ood/config/ondemand.d
%{__install} -pm644 ondemand.d/global_bc_items.yml.erb %{buildroot}%{_sysconfdir}/ood/config/ondemand.d/

for cluster in hydra sofia spe; do
    install -Dpm644 locales/en.yml_$cluster \
        %{buildroot}%{_datadir}/ondemand-vub/$cluster/locales/en.yml
    install -Dpm644 ondemand.d/general_options.yml_$cluster \
        %{buildroot}%{_datadir}/ondemand-vub/$cluster/ondemand.d/general_options.yml
    install -Dpm644 html/custom_styles.css_$cluster \
        %{buildroot}%{_datadir}/ondemand-vub/$cluster/html/custom_styles.css
    install -Dpm644 ood/profile_$cluster \
        %{buildroot}%{_datadir}/ondemand-vub/$cluster/ood/profile
done

%{__mkdir_p} %{buildroot}%{_sysconfdir}/ood/config/apps/dashboard/views
%{__cp} -pr widgets %{buildroot}%{_sysconfdir}/ood/config/apps/dashboard/views/

%files
%defattr(-,root,root,-)
/etc/ood/config/apps/myjobs/templates
/etc/ood/config/apps/dashboard/initializers/ood.rb
/etc/ood/config/apps/dashboard/views/widgets/_news.html
/etc/ood/config/apps/dashboard/views/widgets/_vsc_status.html.erb
/etc/ood/config/ondemand.d/global_bc_items.yml.erb
/var/www/ood/public
/var/www/ood/apps/sys

%files hydra
%{_datadir}/ondemand-vub/hydra/

%files sofia
%{_datadir}/ondemand-vub/sofia/

%files spe
%{_datadir}/ondemand-vub/spe/

%post hydra
%install_cluster_files hydra
# 2610114 is the gid for the babaqus group
chown root:2610114 %{_localstatedir}/www/ood/apps/sys/abaqus
chmod 0750 %{_localstatedir}/www/ood/apps/sys/abaqus
# 2610399 is the gid for the bbigdata2627 group
chown root:2610399 %{_localstatedir}/www/ood/apps/sys/spark
chmod 0750 %{_localstatedir}/www/ood/apps/sys/spark
chmod 0000 %{_localstatedir}/www/ood/apps/sys/spe_desktop

%post sofia
%install_cluster_files sofia
chmod 0000 %{_localstatedir}/www/ood/apps/sys/abaqus
chmod 0000 %{_localstatedir}/www/ood/apps/sys/applied_cfd_desktop
chmod 0000 %{_localstatedir}/www/ood/apps/sys/librechat
chmod 0000 %{_localstatedir}/www/ood/apps/sys/spark
chmod 0000 %{_localstatedir}/www/ood/apps/sys/spe_desktop

%post spe
%install_cluster_files spe
chmod 0000 %{_localstatedir}/www/ood/apps/sys/abaqus
chmod 0000 %{_localstatedir}/www/ood/apps/sys/applied_cfd_desktop
chmod 0000 %{_localstatedir}/www/ood/apps/sys/bc_desktop
chmod 0000 %{_localstatedir}/www/ood/apps/sys/bioimage_analysis_desktop
chmod 0000 %{_localstatedir}/www/ood/apps/sys/b-txt-applications
chmod 0000 %{_localstatedir}/www/ood/apps/sys/code-server
chmod 0000 %{_localstatedir}/www/ood/apps/sys/code-tunnel
chmod 0000 %{_localstatedir}/www/ood/apps/sys/file-editor
chmod 0000 %{_localstatedir}/www/ood/apps/sys/gaussview
chmod 0000 %{_localstatedir}/www/ood/apps/sys/interactive-shell
chmod 0000 %{_localstatedir}/www/ood/apps/sys/jupyter-lab
chmod 0000 %{_localstatedir}/www/ood/apps/sys/KasmVNC_desktop
chmod 0000 %{_localstatedir}/www/ood/apps/sys/librechat
chmod 0000 %{_localstatedir}/www/ood/apps/sys/matlab
chmod 0000 %{_localstatedir}/www/ood/apps/sys/module-browser
chmod 0000 %{_localstatedir}/www/ood/apps/sys/open-webui
chmod 0000 %{_localstatedir}/www/ood/apps/sys/paraview
chmod 0000 %{_localstatedir}/www/ood/apps/sys/projects
chmod 0000 %{_localstatedir}/www/ood/apps/sys/rstudio
chmod 0000 %{_localstatedir}/www/ood/apps/sys/shell
chmod 0000 %{_localstatedir}/www/ood/apps/sys/slicer
chmod 0000 %{_localstatedir}/www/ood/apps/sys/spark
chmod 0000 %{_localstatedir}/www/ood/apps/sys/tensorboard
chmod 0000 %{_localstatedir}/www/ood/apps/sys/vub_desktop

%changelog
* Fri Dec 18 2026 Alex Domingo <alex.domingo.toro@vub.be>
- Add portal configuration for SPE
* Fri Dec 18 2026 Cintia Willemyns <cintia.willemyns@vub.be>
- Fix GPU resource submission errors on Anansi in Chromium-based browsers.
* Fri Dec 11 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Fixes for sofia vnc for new vnc image (EESSI, gpfs)
* Thu Dec 10 2026 Samuel Moors <samuel.moors@vub.be>
- Show VSC status widget on dashboard
* Wed Dec 09 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Prefer hardware egl devices
* Tue Dec 03 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Extract loading of ollama module to common file
* Tue Dec 02 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add a LibreChat with Ollama app
* Tue Nov 23 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Always load latest compatible Ollama w CUDA module
* Tue Nov 10 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Fix second issue with - and _ in file exlorer
* Fri Nov 06 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Fix issue in file explorer for new sofia projects
* Wed Oct 28 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Set Spark executor resources (4 cores, 16g) and cap total cores at 32
* Tue Oct 27 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Submit Spark jobs with the gulon_ood QoS
- Hide Spark app on sofia
* Mon Oct 26 2026 Samuel Moors <samuel.moors@vub.be>
- Add Applied CFD 2026-2027 desktop app under new Courses section
  (hidden on sofia)
* Fri Oct 23 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add two more datasets to the Spark submit form
* Fri Oct 16 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add Spark submit job for big data course (only visible
  to bbigdata2627 group)
* Mon Oct 02 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Deploy ParaView on sofia
- Extract desktop launch logic to file
* Mon Sep 24 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add Ollama option to code-tunnel
* Mon Sep 11 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Fix multinode submission in common_submit
* Mon Aug 10 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Limit max hours to 72 on sofia
* Mon Aug 03 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Export VSC_T1_PROJECTS in sofia profile and add per-project favorite paths in Files app
* Thu Jul 16 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Adapt slicer app for sofia
* Thu Jul 16 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Improve sofia access denied message with VSC hub instructions
* Mon Jul 13 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Adapt rstudio, code-tunnel and code-server apps for sofia
- Add better logging for code-tunnel
* Mon Jul 13 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Load oodegl.sh inside VNC container on sofia
* Mon Jul 06 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Restrict py-2 style override to img tags
* Mon Jul 06 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add D parameter to install for when directory does not exist
* Wed Jul 01 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add fallback for missing site wallpaper
- Use vsc account on zen5_vis
* Tue Jun 30 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Adapt jupyterlab app for sofia
* Tue Jun 30 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add logos and style config for sofia
- Allow overriding of vub_desktop wallpaper
* Tue Jun 30 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Block sofia users without project, refactor spec
- Adapt Files app for sofia
* Fri Jun 26 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Adapt common submission and form fields for sofia
* Tue Jun 23 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Adapt vub-desktop to work on sofia (with xfce in container)
* Tue Jun 23 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Revert OOD_DATAROOT to .ondemand/$VSC_INSTITUTE_LOCAL
* Tue Jun 23 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Revert $HOME in profile script to $VSC_SCRATCH
* Mon Jun 22 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Fix error in profile script and store OOD_DATAROOT in $HOME
- Build subpackages instead of relying on VSC_INSTITUTE_CLUSTER
* Thu Jun 19 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Initial sofia changes to global files to make dashboard work
- Changes OOD_DATAROOT to .ondemand/$VSC_INSTITUTE_CLUSTER
* Thu Jun 11 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add ABAQUS GUI app
* Fri May 29 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add new Ollama version 0.24.0 to Open WebUI
* Wed Apr 29 2026 Yoshi Malaise <yoshi.kris.malaise@vub.be>
- Added b-txt-applications interactive app for public beta testing.
* Mon Mar 30 2026 Samuel Moors <samuel.moors@vub.be>
- Update JupyterLab in 2025a to v4.5.6
- Update dask-labextension in 2025a to use JupyterLab v4.5.6
* Thu Mar 12 2026 Samuel Moors <samuel.moors@vub.be>
- Add ordering comment to submit.yml.erb files
* Tue Mar 11 2026 Cintia Willemyns <cintia.willemyns@vub.be>
- Fix Open WebUI submission when using automatic partition selection
* Fri Mar 06 2026 Bert Droesbeke <bert.droesbeke@vib.be>
- Allow multiple Tensorboard jobs to be launched by the same user by fixing setCookie
* Mon Mar 02 2026 Samuel Moors <samuel.moors@vub.be>
- Add header to advanced section; move bc_num_hours to global bc items
* Thu Feb 24 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add ollama 0.15.6, set OLLAMA_NUM_THREADS and remove 0 shard option from form
* Thu Feb 12 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add BioImage ANalysis app
* Tue Feb 10 2026 Samuel Moors <samuel.moors@vub.be>
- Add automatic partition option and move to advanced section
* Mon Feb 09 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Fix underscore in naming of extra_attributes file
* Fri Feb 06 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Explicitly set ntasks when not given before and limit max cores on anansi
* Fri Feb 06 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Allow overriding of xfce.sh desktop icon setting in script.sh
* Tue Feb 03 2026 Samuel Moors <samuel.moors@vub.be>
- Set default cache dir
* Thu Jan 22 2026 Samuel Moors <samuel.moors@vub.be>
- Add 2025a toolchain apps
* Mon Jan 19 2026 Samuel Moors <samuel.moors@vub.be>
- Small tweaks
* Mon Jan 19 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add a default embedding model for uploading documents
* Tue Jan 13 2026 Samuel Moors <samuel.moors@vub.be>
- Add RPM build github workflow
* Tue Jan 13 2026 Samuel Moors <samuel.moors@vub.be>
- Add _news.html to %files
* Tue Jan 13 2026 Samuel Moors <samuel.moors@vub.be>
- Make Open WebUI icon square to avoid deformation
* Sun Jan 11 2026 Samuel Moors <samuel.moors@vub.be>
- Add recent news to dashboard
* Thu Jan 08 2026 Samuel Moors <samuel.moors@vub.be>
- Increase size of Open WebUI icon
* Thu Jan 08 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Fix Open WebUI Number of hours form item
* Wed Jan 07 2026 Jarne Renders <jarne.thijs.renders@vub.be>
- Add Open WebUI with ollama app
* Wed Dec 02 2025 Alex Domingo <alex.domingo.toro@vub.be>
- Adjust maximum number of hours based on selected cluster
* Fri Nov 21 2025 Samuel Moors <samuel.moors@vub.be>
- Miscellaneous small improvements
* Thu Nov 20 2025 Samuel Moors <samuel.moors@vub.be>
- Use full desktop for GaussView app
* Mon Nov 17 2025 Jarne Renders <jarne.thijs.renders@vub.be>
- Remove tilde from detect.sh in KasmVNC desktop app
* Mon Nov 17 2025 Jarne Renders <jarne.thijs.renders@vub.be>
- Add KasmVNC desktop app
* Mon Nov 17 2025 Samuel Moors <samuel.moors@vub.be>
- Hide copy-paste clutter by default in interactive shell cards
* Sat Nov 15 2025 Samuel Moors <samuel.moors@vub.be>
- Use common xfce desktop for Desktop app
* Thu Nov 13 2025 Ward Poelmans <ward.poelmans@vub.be>
- Create bookmarks for VSC directories
* Tue Nov 11 2025 Samuel Moors <samuel.moors@vub.be>
- Add 3D Slicer app
* Wed Nov 05 2025 Alex Domingo <alex.domingo.toro@vub.be>
- Make custom nodes option in advanced section
* Thu Oct 30 2025 Jarne Renders <jarne.thijs.renders@vub.be>
- Update forms for requesting shards on anansi
* Thu Oct 16 2025 Samuel Moors <samuel.moors@vub.be>
- Add ParaView app
* Mon Sep 29 2025 Samuel Moors <samuel.moors@vub.be>
- Set graphics backend
* Thu Jul 10 2025 Alex Domingo <alex.domingo.toro@vub.be>
- Reorganize app scripts by reusing common template snippets
* Sun Jun 29 2025 Ward Poelmans <ward.poelmans@vub.be>
- Use VSC url for ood docs
* Tue Jun 10 2025 Alex Domingo <alex.domingo.toro@vub.be>
- Pin modules of matlab-proxy to each MATLAB version
* Fri Jun 06 2025 Alex Domingo <alex.domingo.toro@vub.be>
- Update JupyterLab with 2024a environment and simplify its form
* Thu Jun 05 2025 Alex Domingo <alex.domingo.toro@vub.be>
- Update Rstudio with 2024a environment and simplify its form
* Fri May 23 2025 Ward Poelmans <ward.poelmans@vub.be>
- Fix tmux option
* Mon Apr 28 2025 Ward Poelmans <ward.poelmans@vub.be>
- The new zen5 have 128 cores per node
* Tue Apr 22 2025 Alex Domingo <alex.domingo.toro@vub.be>
- Disable session locking in RStudio
* Thu Mar 27 2025 Ward Poelmans <ward.poelmans@vub.be>
- Bump wait time to 10 minutes and some debugging output
* Wed Mar 12 2025 Ward Poelmans <ward.poelmans@vub.be>
- Add link to docs
* Tue Mar 11 2025 Samuel Moors <samuel.moors@vub.be>
- Hide advanced options behind a checkbox
* Mon Mar 10 2025 Ward Poelmans <ward.poelmans@vub.be>
- Drop locale as we fixed the title in the metadata
* Fri Mar 07 2025 Samuel Moors <samuel.moors@vub.be>
- Harmonize module version labels
* Thu Mar 06 2025 Samuel Moors <samuel.moors@vub.be>
- Move locales and general options out of quattor into files
* Mon Mar 03 2025 Samuel Moors <samuel.moors@vub.be>
- Small updates
* Sat Mar 01 2025 Samuel Moors <samuel.moors@vub.be>
- Use absolute paths for TensorBoard
- More css tweaks
* Fri Feb 28 2025 Samuel Moors <samuel.moors@vub.be>
- Update icons + some css tweaks
* Thu Feb 27 2025 Samuel Moors <samuel.moors@vub.be>
- Wait until TensorBoard is ready
* Wed Feb 26 2025 Samuel Moors <samuel.moors@vub.be>
- Add symlinks for MATLAB and VS Code
- Set XDG_DATA_HOME for RStudio
- Change user-data-dir for code-server
* Tue Feb 25 2025 Ward Poelmans <ward.poelmans@vub.be>
- Unversioned code-server module load
* Mon Feb 24 2025 Samuel Moors <samuel.moors@vub.be>
- Revert to bc_num_hours also for desktop and gaussview
* Fri Feb 21 2025 Samuel Moors <samuel.moors@vub.be>
- Various updates
* Sat Feb 15 2025 Samuel Moors <samuel.moors@vub.be>
- Use common before.sh file for all apps
* Wed Feb 12 2025 Samuel Moors <samuel.moors@vub.be>
- Use global form items
* Mon Feb 10 2025 Samuel Moors <samuel.moors@vub.be>
- Fix clean workspace option
* Sat Feb 08 2025 Samuel Moors <samuel.moors@vub.be>
- Add checkbox to start with clean workspace for RStudio
* Thu Feb 06 2025 Samuel Moors <samuel.moors@vub.be>
- Add nglview and py3dmol extensions to jupyterlab
- Fix execute permissions for RStudio rsession.sh script
* Mon Feb 03 2025 Ward Poelmans <ward.poelmans@vub.be>
- Fix shebangs so rpmbuild leaves them alone
* Sun Feb 02 2025 Ward Poelmans <ward.poelmans@vub.be>
- Added apps
* Fri Jan 31 2025 Ward Poelmans <ward.poelmans@vub.be>
- First version
