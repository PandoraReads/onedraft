(()=>{var po=Object.create;var we=Object.defineProperty;var _o=Object.getOwnPropertyDescriptor;var mo=Object.getOwnPropertyNames;var ho=Object.getPrototypeOf,go=Object.prototype.hasOwnProperty;var Re=(e,t)=>()=>(e&&(t=e(e=0)),t);var vo=(e,t)=>()=>(t||e((t={exports:{}}).exports,t),t.exports),Ct=(e,t)=>{for(var r in t)we(e,r,{get:t[r],enumerable:!0})},Pt=(e,t,r,o)=>{if(t&&typeof t=="object"||typeof t=="function")for(let n of mo(t))!go.call(e,n)&&n!==r&&we(e,n,{get:()=>t[n],enumerable:!(o=_o(t,n))||o.enumerable});return e};var Ut=(e,t,r)=>(r=e!=null?po(ho(e)):{},Pt(t||!e||!e.__esModule?we(r,"default",{value:e,enumerable:!0}):r,e)),Mt=e=>Pt(we({},"__esModule",{value:!0}),e);function H(e,t){for(var r in t)e[r]=t[r];return e}function Ye(e){e&&e.parentNode&&e.parentNode.removeChild(e)}function F(e,t,r){var o,n,i,s={};for(i in t)i=="key"?o=t[i]:i=="ref"?n=t[i]:s[i]=t[i];if(arguments.length>2&&(s.children=arguments.length>3?me.call(arguments,2):r),typeof e=="function"&&e.defaultProps!=null)for(i in e.defaultProps)s[i]===void 0&&(s[i]=e.defaultProps[i]);return pe(e,s,o,n,null)}function pe(e,t,r,o,n){var i={type:e,props:t,key:r,ref:o,__k:null,__:null,__b:0,__e:null,__c:null,constructor:void 0,__v:n??++Ft,__i:-1,__u:0};return n==null&&h.vnode!=null&&h.vnode(i),i}function Pe(){return{current:null}}function I(e){return e.children}function V(e,t){this.props=e,this.context=t}function ie(e,t){if(t==null)return e.__?ie(e.__,e.__i+1):null;for(var r;t<e.__k.length;t++)if((r=e.__k[t])!=null&&r.__e!=null)return r.__e;return typeof e.type=="function"?ie(e):null}function Lt(e){var t,r;if((e=e.__)!=null&&e.__c!=null){for(e.__e=e.__c.base=null,t=0;t<e.__k.length;t++)if((r=e.__k[t])!=null&&r.__e!=null){e.__e=e.__c.base=r.__e;break}return Lt(e)}}function je(e){(!e.__d&&(e.__d=!0)&&ee.push(e)&&!Ce.__r++||At!=h.debounceRendering)&&((At=h.debounceRendering)||It)(Ce)}function Ce(){for(var e,t,r,o,n,i,s,a=1;ee.length;)ee.length>a&&ee.sort(kt),e=ee.shift(),a=ee.length,e.__d&&(r=void 0,o=void 0,n=(o=(t=e).__v).__e,i=[],s=[],t.__P&&((r=H({},o)).__v=o.__v+1,h.vnode&&h.vnode(r),Je(t.__P,r,o,t.__n,t.__P.namespaceURI,32&o.__u?[n]:null,i,n??ie(o),!!(32&o.__u),s),r.__v=o.__v,r.__.__k[r.__i]=r,Ht(i,r,s),o.__e=o.__=null,r.__e!=n&&Lt(r)));Ce.__r=0}function zt(e,t,r,o,n,i,s,a,c,u,p){var l,_,d,g,v,f,m,x=o&&o.__k||Ot,P=t.length;for(c=yo(r,t,x,c,P),l=0;l<P;l++)(d=r.__k[l])!=null&&(_=d.__i==-1?_e:x[d.__i]||_e,d.__i=l,f=Je(e,d,_,n,i,s,a,c,u,p),g=d.__e,d.ref&&_.ref!=d.ref&&(_.ref&&Ze(_.ref,null,d),p.push(d.ref,d.__c||g,d)),v==null&&g!=null&&(v=g),(m=!!(4&d.__u))||_.__k===d.__k?c=Nt(d,c,e,m):typeof d.type=="function"&&f!==void 0?c=f:g&&(c=g.nextSibling),d.__u&=-7);return r.__e=v,c}function yo(e,t,r,o,n){var i,s,a,c,u,p=r.length,l=p,_=0;for(e.__k=new Array(n),i=0;i<n;i++)(s=t[i])!=null&&typeof s!="boolean"&&typeof s!="function"?(typeof s=="string"||typeof s=="number"||typeof s=="bigint"||s.constructor==String?s=e.__k[i]=pe(null,s,null,null,null):de(s)?s=e.__k[i]=pe(I,{children:s},null,null,null):s.constructor===void 0&&s.__b>0?s=e.__k[i]=pe(s.type,s.props,s.key,s.ref?s.ref:null,s.__v):e.__k[i]=s,c=i+_,s.__=e,s.__b=e.__b+1,a=null,(u=s.__i=So(s,r,c,l))!=-1&&(l--,(a=r[u])&&(a.__u|=2)),a==null||a.__v==null?(u==-1&&(n>p?_--:n<p&&_++),typeof s.type!="function"&&(s.__u|=4)):u!=c&&(u==c-1?_--:u==c+1?_++:(u>c?_--:_++,s.__u|=4))):e.__k[i]=null;if(l)for(i=0;i<p;i++)(a=r[i])!=null&&(2&a.__u)==0&&(a.__e==o&&(o=ie(a)),Gt(a,a));return o}function Nt(e,t,r,o){var n,i;if(typeof e.type=="function"){for(n=e.__k,i=0;n&&i<n.length;i++)n[i]&&(n[i].__=e,t=Nt(n[i],t,r,o));return t}e.__e!=t&&(o&&(t&&e.type&&!t.parentNode&&(t=ie(e)),r.insertBefore(e.__e,t||null)),t=e.__e);do t=t&&t.nextSibling;while(t!=null&&t.nodeType==8);return t}function W(e,t){return t=t||[],e==null||typeof e=="boolean"||(de(e)?e.some(function(r){W(r,t)}):t.push(e)),t}function So(e,t,r,o){var n,i,s,a=e.key,c=e.type,u=t[r],p=u!=null&&(2&u.__u)==0;if(u===null&&a==null||p&&a==u.key&&c==u.type)return r;if(o>(p?1:0)){for(n=r-1,i=r+1;n>=0||i<t.length;)if((u=t[s=n>=0?n--:i++])!=null&&(2&u.__u)==0&&a==u.key&&c==u.type)return s}return-1}function Tt(e,t,r){t[0]=="-"?e.setProperty(t,r??""):e[t]=r==null?"":typeof r!="number"||bo.test(t)?r:r+"px"}function Ee(e,t,r,o,n){var i,s;e:if(t=="style")if(typeof r=="string")e.style.cssText=r;else{if(typeof o=="string"&&(e.style.cssText=o=""),o)for(t in o)r&&t in r||Tt(e.style,t,"");if(r)for(t in r)o&&r[t]==o[t]||Tt(e.style,t,r[t])}else if(t[0]=="o"&&t[1]=="n")i=t!=(t=t.replace(Vt,"$1")),s=t.toLowerCase(),t=s in e||t=="onFocusOut"||t=="onFocusIn"?s.slice(2):t.slice(2),e.l||(e.l={}),e.l[t+i]=r,r?o?r.u=o.u:(r.u=Xe,e.addEventListener(t,i?$e:Ge,i)):e.removeEventListener(t,i?$e:Ge,i);else{if(n=="http://www.w3.org/2000/svg")t=t.replace(/xlink(H|:h)/,"h").replace(/sName$/,"s");else if(t!="width"&&t!="height"&&t!="href"&&t!="list"&&t!="form"&&t!="tabIndex"&&t!="download"&&t!="rowSpan"&&t!="colSpan"&&t!="role"&&t!="popover"&&t in e)try{e[t]=r??"";break e}catch{}typeof r=="function"||(r==null||r===!1&&t[4]!="-"?e.removeAttribute(t):e.setAttribute(t,t=="popover"&&r==1?"":r))}}function Bt(e){return function(t){if(this.l){var r=this.l[t.type+e];if(t.t==null)t.t=Xe++;else if(t.t<r.u)return;return r(h.event?h.event(t):t)}}}function Je(e,t,r,o,n,i,s,a,c,u){var p,l,_,d,g,v,f,m,x,P,U,T,w,C,N,B,j,A=t.type;if(t.constructor!==void 0)return null;128&r.__u&&(c=!!(32&r.__u),i=[a=t.__e=r.__e]),(p=h.__b)&&p(t);e:if(typeof A=="function")try{if(m=t.props,x="prototype"in A&&A.prototype.render,P=(p=A.contextType)&&o[p.__c],U=p?P?P.props.value:p.__:o,r.__c?f=(l=t.__c=r.__c).__=l.__E:(x?t.__c=l=new A(m,U):(t.__c=l=new V(m,U),l.constructor=A,l.render=Ro),P&&P.sub(l),l.state||(l.state={}),l.__n=o,_=l.__d=!0,l.__h=[],l._sb=[]),x&&l.__s==null&&(l.__s=l.state),x&&A.getDerivedStateFromProps!=null&&(l.__s==l.state&&(l.__s=H({},l.__s)),H(l.__s,A.getDerivedStateFromProps(m,l.__s))),d=l.props,g=l.state,l.__v=t,_)x&&A.getDerivedStateFromProps==null&&l.componentWillMount!=null&&l.componentWillMount(),x&&l.componentDidMount!=null&&l.__h.push(l.componentDidMount);else{if(x&&A.getDerivedStateFromProps==null&&m!==d&&l.componentWillReceiveProps!=null&&l.componentWillReceiveProps(m,U),t.__v==r.__v||!l.__e&&l.shouldComponentUpdate!=null&&l.shouldComponentUpdate(m,l.__s,U)===!1){for(t.__v!=r.__v&&(l.props=m,l.state=l.__s,l.__d=!1),t.__e=r.__e,t.__k=r.__k,t.__k.some(function(D){D&&(D.__=t)}),T=0;T<l._sb.length;T++)l.__h.push(l._sb[T]);l._sb=[],l.__h.length&&s.push(l);break e}l.componentWillUpdate!=null&&l.componentWillUpdate(m,l.__s,U),x&&l.componentDidUpdate!=null&&l.__h.push(function(){l.componentDidUpdate(d,g,v)})}if(l.context=U,l.props=m,l.__P=e,l.__e=!1,w=h.__r,C=0,x){for(l.state=l.__s,l.__d=!1,w&&w(t),p=l.render(l.props,l.state,l.context),N=0;N<l._sb.length;N++)l.__h.push(l._sb[N]);l._sb=[]}else do l.__d=!1,w&&w(t),p=l.render(l.props,l.state,l.context),l.state=l.__s;while(l.__d&&++C<25);l.state=l.__s,l.getChildContext!=null&&(o=H(H({},o),l.getChildContext())),x&&!_&&l.getSnapshotBeforeUpdate!=null&&(v=l.getSnapshotBeforeUpdate(d,g)),B=p,p!=null&&p.type===I&&p.key==null&&(B=Wt(p.props.children)),a=zt(e,de(B)?B:[B],t,r,o,n,i,s,a,c,u),l.base=t.__e,t.__u&=-161,l.__h.length&&s.push(l),f&&(l.__E=l.__=null)}catch(D){if(t.__v=null,c||i!=null)if(D.then){for(t.__u|=c?160:128;a&&a.nodeType==8&&a.nextSibling;)a=a.nextSibling;i[i.indexOf(a)]=null,t.__e=a}else{for(j=i.length;j--;)Ye(i[j]);qe(t)}else t.__e=r.__e,t.__k=r.__k,D.then||qe(t);h.__e(D,t,r)}else i==null&&t.__v==r.__v?(t.__k=r.__k,t.__e=r.__e):a=t.__e=wo(r.__e,t,r,o,n,i,s,c,u);return(p=h.diffed)&&p(t),128&t.__u?void 0:a}function qe(e){e&&e.__c&&(e.__c.__e=!0),e&&e.__k&&e.__k.forEach(qe)}function Ht(e,t,r){for(var o=0;o<r.length;o++)Ze(r[o],r[++o],r[++o]);h.__c&&h.__c(t,e),e.some(function(n){try{e=n.__h,n.__h=[],e.some(function(i){i.call(n)})}catch(i){h.__e(i,n.__v)}})}function Wt(e){return typeof e!="object"||e==null||e.__b&&e.__b>0?e:de(e)?e.map(Wt):H({},e)}function wo(e,t,r,o,n,i,s,a,c){var u,p,l,_,d,g,v,f=r.props||_e,m=t.props,x=t.type;if(x=="svg"?n="http://www.w3.org/2000/svg":x=="math"?n="http://www.w3.org/1998/Math/MathML":n||(n="http://www.w3.org/1999/xhtml"),i!=null){for(u=0;u<i.length;u++)if((d=i[u])&&"setAttribute"in d==!!x&&(x?d.localName==x:d.nodeType==3)){e=d,i[u]=null;break}}if(e==null){if(x==null)return document.createTextNode(m);e=document.createElementNS(n,x,m.is&&m),a&&(h.__m&&h.__m(t,i),a=!1),i=null}if(x==null)f===m||a&&e.data==m||(e.data=m);else{if(i=i&&me.call(e.childNodes),!a&&i!=null)for(f={},u=0;u<e.attributes.length;u++)f[(d=e.attributes[u]).name]=d.value;for(u in f)if(d=f[u],u!="children"){if(u=="dangerouslySetInnerHTML")l=d;else if(!(u in m)){if(u=="value"&&"defaultValue"in m||u=="checked"&&"defaultChecked"in m)continue;Ee(e,u,null,d,n)}}for(u in m)d=m[u],u=="children"?_=d:u=="dangerouslySetInnerHTML"?p=d:u=="value"?g=d:u=="checked"?v=d:a&&typeof d!="function"||f[u]===d||Ee(e,u,d,f[u],n);if(p)a||l&&(p.__html==l.__html||p.__html==e.innerHTML)||(e.innerHTML=p.__html),t.__k=[];else if(l&&(e.innerHTML=""),zt(t.type=="template"?e.content:e,de(_)?_:[_],t,r,o,x=="foreignObject"?"http://www.w3.org/1999/xhtml":n,i,s,i?i[0]:r.__k&&ie(r,0),a,c),i!=null)for(u=i.length;u--;)Ye(i[u]);a||(u="value",x=="progress"&&g==null?e.removeAttribute("value"):g!=null&&(g!==e[u]||x=="progress"&&!g||x=="option"&&g!=f[u])&&Ee(e,u,g,f[u],n),u="checked",v!=null&&v!=e[u]&&Ee(e,u,v,f[u],n))}return e}function Ze(e,t,r){try{if(typeof e=="function"){var o=typeof e.__u=="function";o&&e.__u(),o&&t==null||(e.__u=e(t))}else e.current=t}catch(n){h.__e(n,r)}}function Gt(e,t,r){var o,n;if(h.unmount&&h.unmount(e),(o=e.ref)&&(o.current&&o.current!=e.__e||Ze(o,null,t)),(o=e.__c)!=null){if(o.componentWillUnmount)try{o.componentWillUnmount()}catch(i){h.__e(i,t)}o.base=o.__P=null}if(o=e.__k)for(n=0;n<o.length;n++)o[n]&&Gt(o[n],t,r||typeof e.type!="function");r||Ye(e.__e),e.__c=e.__=e.__e=void 0}function Ro(e,t,r){return this.constructor(e,r)}function K(e,t,r){var o,n,i,s;t==document&&(t=document.documentElement),h.__&&h.__(e,t),n=(o=typeof r=="function")?null:r&&r.__k||t.__k,i=[],s=[],Je(t,e=(!o&&r||t).__k=F(I,null,[e]),n||_e,_e,t.namespaceURI,!o&&r?[r]:n?null:t.firstChild?me.call(t.childNodes):null,i,!o&&r?r:n?n.__e:t.firstChild,o,s),Ht(i,e,s)}function Ke(e,t){K(e,t,Ke)}function $t(e,t,r){var o,n,i,s,a=H({},e.props);for(i in e.type&&e.type.defaultProps&&(s=e.type.defaultProps),t)i=="key"?o=t[i]:i=="ref"?n=t[i]:a[i]=t[i]===void 0&&s!=null?s[i]:t[i];return arguments.length>2&&(a.children=arguments.length>3?me.call(arguments,2):r),pe(e.type,a,o||e.key,n||e.ref,null)}function se(e){function t(r){var o,n;return this.getChildContext||(o=new Set,(n={})[t.__c]=this,this.getChildContext=function(){return n},this.componentWillUnmount=function(){o=null},this.shouldComponentUpdate=function(i){this.props.value!=i.value&&o.forEach(function(s){s.__e=!0,je(s)})},this.sub=function(i){o.add(i);var s=i.componentWillUnmount;i.componentWillUnmount=function(){o&&o.delete(i),s&&s.call(i)}}),r.children}return t.__c="__cC"+Dt++,t.__=e,t.Provider=t.__l=(t.Consumer=function(r,o){return r.children(o)}).contextType=t,t}var me,h,Ft,xo,ee,At,It,kt,Vt,Xe,Ge,$e,Dt,_e,Ot,bo,de,X=Re(()=>{_e={},Ot=[],bo=/acit|ex(?:s|g|n|p|$)|rph|grid|ows|mnc|ntw|ine[ch]|zoo|^ord|itera/i,de=Array.isArray;me=Ot.slice,h={__e:function(e,t,r,o){for(var n,i,s;t=t.__;)if((n=t.__c)&&!n.__)try{if((i=n.constructor)&&i.getDerivedStateFromError!=null&&(n.setState(i.getDerivedStateFromError(e)),s=n.__d),n.componentDidCatch!=null&&(n.componentDidCatch(e,o||{}),s=n.__d),s)return n.__E=n}catch(a){e=a}throw e}},Ft=0,xo=function(e){return e!=null&&e.constructor===void 0},V.prototype.setState=function(e,t){var r;r=this.__s!=null&&this.__s!=this.state?this.__s:this.__s=H({},this.state),typeof e=="function"&&(e=e(H({},r),this.props)),e&&H(r,e),e!=null&&this.__v&&(t&&this._sb.push(t),je(this))},V.prototype.forceUpdate=function(e){this.__v&&(this.__e=!0,e&&this.__h.push(e),je(this))},V.prototype.render=I,ee=[],It=typeof Promise=="function"?Promise.prototype.then.bind(Promise.resolve()):setTimeout,kt=function(e,t){return e.__v.__b-t.__v.__b},Ce.__r=0,Vt=/(PointerCapture)$|Capture$/i,Xe=0,Ge=Bt(!1),$e=Bt(!0),Dt=0});function te(e,t){E.__h&&E.__h(y,e,ae||t),ae=0;var r=y.__H||(y.__H={__:[],__h:[]});return e>=r.__.length&&r.__.push({}),r.__[e]}function O(e){return ae=1,he(tr,e)}function he(e,t,r){var o=te(Y++,2);if(o.t=e,!o.__c&&(o.__=[r?r(t):tr(void 0,t),function(a){var c=o.__N?o.__N[0]:o.__[0],u=o.t(c,a);c!==u&&(o.__N=[u,o.__[1]],o.__c.setState({}))}],o.__c=y,!y.__f)){var n=function(a,c,u){if(!o.__c.__H)return!0;var p=o.__c.__H.__.filter(function(_){return!!_.__c});if(p.every(function(_){return!_.__N}))return!i||i.call(this,a,c,u);var l=o.__c.props!==a;return p.forEach(function(_){if(_.__N){var d=_.__[0];_.__=_.__N,_.__N=void 0,d!==_.__[0]&&(l=!0)}}),i&&i.call(this,a,c,u)||l};y.__f=!0;var i=y.shouldComponentUpdate,s=y.componentWillUpdate;y.componentWillUpdate=function(a,c,u){if(this.__e){var p=i;i=void 0,n(a,c,u),i=p}s&&s.call(this,a,c,u)},y.shouldComponentUpdate=n}return o.__N||o.__}function L(e,t){var r=te(Y++,3);!E.__s&&tt(r.__H,t)&&(r.__=e,r.u=t,y.__H.__h.push(r))}function J(e,t){var r=te(Y++,4);!E.__s&&tt(r.__H,t)&&(r.__=e,r.u=t,y.__h.push(r))}function G(e){return ae=5,$(function(){return{current:e}},[])}function Me(e,t,r){ae=6,J(function(){if(typeof e=="function"){var o=e(t());return function(){e(null),o&&typeof o=="function"&&o()}}if(e)return e.current=t(),function(){return e.current=null}},r==null?r:r.concat(e))}function $(e,t){var r=te(Y++,7);return tt(r.__H,t)&&(r.__=e(),r.__H=t,r.__h=e),r.__}function Q(e,t){return ae=8,$(function(){return e},t)}function le(e){var t=y.context[e.__c],r=te(Y++,9);return r.c=e,t?(r.__==null&&(r.__=!0,t.sub(y)),t.props.value):e.__}function Ae(e,t){E.useDebugValue&&E.useDebugValue(t?t(e):e)}function Eo(e){var t=te(Y++,10),r=O();return t.__=e,y.componentDidCatch||(y.componentDidCatch=function(o,n){t.__&&t.__(o,n),r[1](o)}),[r[0],function(){r[1](void 0)}]}function Te(){var e=te(Y++,11);if(!e.__){for(var t=y.__v;t!==null&&!t.__m&&t.__!==null;)t=t.__;var r=t.__m||(t.__m=[0,0]);e.__="P"+r[0]+"-"+r[1]++}return e.__}function Co(){for(var e;e=er.shift();)if(e.__P&&e.__H)try{e.__H.__h.forEach(Ue),e.__H.__h.forEach(et),e.__H.__h=[]}catch(t){e.__H.__h=[],E.__e(t,e.__v)}}function Po(e){var t,r=function(){clearTimeout(o),Qt&&cancelAnimationFrame(t),setTimeout(e)},o=setTimeout(r,35);Qt&&(t=requestAnimationFrame(r))}function Ue(e){var t=y,r=e.__c;typeof r=="function"&&(e.__c=void 0,r()),y=t}function et(e){var t=y;e.__c=e.__(),y=t}function tt(e,t){return!e||e.length!==t.length||t.some(function(r,o){return r!==e[o]})}function tr(e,t){return typeof t=="function"?t(e):t}var Y,y,Qe,jt,ae,er,E,qt,Xt,Yt,Jt,Zt,Kt,Qt,Be=Re(()=>{X();ae=0,er=[],E=h,qt=E.__b,Xt=E.__r,Yt=E.diffed,Jt=E.__c,Zt=E.unmount,Kt=E.__;E.__b=function(e){y=null,qt&&qt(e)},E.__=function(e,t){e&&t.__k&&t.__k.__m&&(e.__m=t.__k.__m),Kt&&Kt(e,t)},E.__r=function(e){Xt&&Xt(e),Y=0;var t=(y=e.__c).__H;t&&(Qe===y?(t.__h=[],y.__h=[],t.__.forEach(function(r){r.__N&&(r.__=r.__N),r.u=r.__N=void 0})):(t.__h.forEach(Ue),t.__h.forEach(et),t.__h=[],Y=0)),Qe=y},E.diffed=function(e){Yt&&Yt(e);var t=e.__c;t&&t.__H&&(t.__H.__h.length&&(er.push(t)!==1&&jt===E.requestAnimationFrame||((jt=E.requestAnimationFrame)||Po)(Co)),t.__H.__.forEach(function(r){r.u&&(r.__H=r.u),r.u=void 0})),Qe=y=null},E.__c=function(e,t){t.some(function(r){try{r.__h.forEach(Ue),r.__h=r.__h.filter(function(o){return!o.__||et(o)})}catch(o){t.some(function(n){n.__h&&(n.__h=[])}),t=[],E.__e(o,r.__v)}}),Jt&&Jt(e,t)},E.unmount=function(e){Zt&&Zt(e);var t,r=e.__c;r&&r.__H&&(r.__H.__.forEach(function(o){try{Ue(o)}catch(n){t=n}}),r.__H=void 0,t&&E.__e(t,r.__v))};Qt=typeof requestAnimationFrame=="function"});var ct={};Ct(ct,{Children:()=>fr,Component:()=>V,Fragment:()=>I,PureComponent:()=>Fe,StrictMode:()=>Mr,Suspense:()=>ge,SuspenseList:()=>ue,__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED:()=>br,cloneElement:()=>Rr,createContext:()=>se,createElement:()=>F,createFactory:()=>yr,createPortal:()=>hr,createRef:()=>Pe,default:()=>Ho,findDOMNode:()=>Cr,flushSync:()=>Ur,forwardRef:()=>ke,hydrate:()=>xr,isElement:()=>Ar,isFragment:()=>Sr,isMemo:()=>wr,isValidElement:()=>ve,lazy:()=>dr,memo:()=>Ie,render:()=>vr,startTransition:()=>it,unmountComponentAtNode:()=>Er,unstable_batchedUpdates:()=>Pr,useCallback:()=>Q,useContext:()=>le,useDebugValue:()=>Ae,useDeferredValue:()=>st,useEffect:()=>L,useErrorBoundary:()=>Eo,useId:()=>Te,useImperativeHandle:()=>Me,useInsertionEffect:()=>lt,useLayoutEffect:()=>J,useMemo:()=>$,useReducer:()=>he,useRef:()=>G,useState:()=>O,useSyncExternalStore:()=>nt,useTransition:()=>at,version:()=>No});function cr(e,t){for(var r in t)e[r]=t[r];return e}function ot(e,t){for(var r in e)if(r!=="__source"&&!(r in t))return!0;for(var o in t)if(o!=="__source"&&e[o]!==t[o])return!0;return!1}function nt(e,t){var r=t(),o=O({t:{__:r,u:t}}),n=o[0].t,i=o[1];return J(function(){n.__=r,n.u=t,rt(n)&&i({t:n})},[e,r,t]),L(function(){return rt(n)&&i({t:n}),e(function(){rt(n)&&i({t:n})})},[e]),r}function rt(e){var t,r,o=e.u,n=e.__;try{var i=o();return!((t=n)===(r=i)&&(t!==0||1/t==1/r)||t!=t&&r!=r)}catch{return!0}}function it(e){e()}function st(e){return e}function at(){return[!1,it]}function Fe(e,t){this.props=e,this.context=t}function Ie(e,t){function r(n){var i=this.props.ref,s=i==n.ref;return!s&&i&&(i.call?i(null):i.current=null),t?!t(this.props,n)||!s:ot(this.props,n)}function o(n){return this.shouldComponentUpdate=r,F(e,n)}return o.displayName="Memo("+(e.displayName||e.name)+")",o.prototype.isReactComponent=!0,o.__f=!0,o.type=e,o}function ke(e){function t(r){var o=cr({},r);return delete o.ref,e(o,r.ref||null)}return t.$$typeof=Uo,t.render=e,t.prototype.isReactComponent=t.__f=!0,t.displayName="ForwardRef("+(e.displayName||e.name)+")",t}function pr(e,t,r){return e&&(e.__c&&e.__c.__H&&(e.__c.__H.__.forEach(function(o){typeof o.__c=="function"&&o.__c()}),e.__c.__H=null),(e=cr({},e)).__c!=null&&(e.__c.__P===r&&(e.__c.__P=t),e.__c.__e=!0,e.__c=null),e.__k=e.__k&&e.__k.map(function(o){return pr(o,t,r)})),e}function _r(e,t,r){return e&&r&&(e.__v=null,e.__k=e.__k&&e.__k.map(function(o){return _r(o,t,r)}),e.__c&&e.__c.__P===t&&(e.__e&&r.appendChild(e.__e),e.__c.__e=!0,e.__c.__P=r)),e}function ge(){this.__u=0,this.o=null,this.__b=null}function mr(e){var t=e.__.__c;return t&&t.__a&&t.__a(e)}function dr(e){var t,r,o,n=null;function i(s){if(t||(t=e()).then(function(a){a&&(n=a.default||a),o=!0},function(a){r=a,o=!0}),r)throw r;if(!o)throw t;return n?F(n,s):null}return i.displayName="Lazy",i.__f=!0,i}function ue(){this.i=null,this.l=null}function Ao(e){return this.getChildContext=function(){return e.context},e.children}function To(e){var t=this,r=e.h;if(t.componentWillUnmount=function(){K(null,t.v),t.v=null,t.h=null},t.h&&t.h!==r&&t.componentWillUnmount(),!t.v){for(var o=t.__v;o!==null&&!o.__m&&o.__!==null;)o=o.__;t.h=r,t.v={nodeType:1,parentNode:r,childNodes:[],__k:{__m:o.__m},contains:function(){return!0},insertBefore:function(n,i){this.childNodes.push(n),t.h.insertBefore(n,i)},removeChild:function(n){this.childNodes.splice(this.childNodes.indexOf(n)>>>1,1),t.h.removeChild(n)}}}K(F(Ao,{context:t.context},e.__v),t.v)}function hr(e,t){var r=F(To,{__v:e,h:t});return r.containerInfo=t,r}function vr(e,t,r){return t.__k==null&&(t.textContent=""),K(e,t),typeof r=="function"&&r(),e?e.__c:null}function xr(e,t,r){return Ke(e,t),typeof r=="function"&&r(),e?e.__c:null}function Do(){}function Oo(){return this.cancelBubble}function Lo(){return this.defaultPrevented}function yr(e){return F.bind(null,e)}function ve(e){return!!e&&e.$$typeof===gr}function Sr(e){return ve(e)&&e.type===I}function wr(e){return!!e&&!!e.displayName&&(typeof e.displayName=="string"||e.displayName instanceof String)&&e.displayName.startsWith("Memo(")}function Rr(e){return ve(e)?$t.apply(null,arguments):e}function Er(e){return!!e.__k&&(K(null,e),!0)}function Cr(e){return e&&(e.base||e.nodeType===1&&e)||null}var lt,rr,Uo,or,fr,Mo,nr,ir,gr,Bo,Fo,Io,ko,Vo,sr,ut,zo,ar,lr,ur,br,No,Pr,Ur,Mr,Ar,Ho,re=Re(()=>{X();X();Be();Be();lt=J;(Fe.prototype=new V).isPureReactComponent=!0,Fe.prototype.shouldComponentUpdate=function(e,t){return ot(this.props,e)||ot(this.state,t)};rr=h.__b;h.__b=function(e){e.type&&e.type.__f&&e.ref&&(e.props.ref=e.ref,e.ref=null),rr&&rr(e)};Uo=typeof Symbol<"u"&&Symbol.for&&Symbol.for("react.forward_ref")||3911;or=function(e,t){return e==null?null:W(W(e).map(t))},fr={map:or,forEach:or,count:function(e){return e?W(e).length:0},only:function(e){var t=W(e);if(t.length!==1)throw"Children.only";return t[0]},toArray:W},Mo=h.__e;h.__e=function(e,t,r,o){if(e.then){for(var n,i=t;i=i.__;)if((n=i.__c)&&n.__c)return t.__e==null&&(t.__e=r.__e,t.__k=r.__k),n.__c(e,t)}Mo(e,t,r,o)};nr=h.unmount;h.unmount=function(e){var t=e.__c;t&&t.__R&&t.__R(),t&&32&e.__u&&(e.type=null),nr&&nr(e)},(ge.prototype=new V).__c=function(e,t){var r=t.__c,o=this;o.o==null&&(o.o=[]),o.o.push(r);var n=mr(o.__v),i=!1,s=function(){i||(i=!0,r.__R=null,n?n(a):a())};r.__R=s;var a=function(){if(!--o.__u){if(o.state.__a){var c=o.state.__a;o.__v.__k[0]=_r(c,c.__c.__P,c.__c.__O)}var u;for(o.setState({__a:o.__b=null});u=o.o.pop();)u.forceUpdate()}};o.__u++||32&t.__u||o.setState({__a:o.__b=o.__v.__k[0]}),e.then(s,s)},ge.prototype.componentWillUnmount=function(){this.o=[]},ge.prototype.render=function(e,t){if(this.__b){if(this.__v.__k){var r=document.createElement("div"),o=this.__v.__k[0].__c;this.__v.__k[0]=pr(this.__b,r,o.__O=o.__P)}this.__b=null}var n=t.__a&&F(I,null,e.fallback);return n&&(n.__u&=-33),[F(I,null,t.__a?null:e.children),n]};ir=function(e,t,r){if(++r[1]===r[0]&&e.l.delete(t),e.props.revealOrder&&(e.props.revealOrder[0]!=="t"||!e.l.size))for(r=e.i;r;){for(;r.length>3;)r.pop()();if(r[1]<r[0])break;e.i=r=r[2]}};(ue.prototype=new V).__a=function(e){var t=this,r=mr(t.__v),o=t.l.get(e);return o[0]++,function(n){var i=function(){t.props.revealOrder?(o.push(n),ir(t,e,o)):n()};r?r(i):i()}},ue.prototype.render=function(e){this.i=null,this.l=new Map;var t=W(e.children);e.revealOrder&&e.revealOrder[0]==="b"&&t.reverse();for(var r=t.length;r--;)this.l.set(t[r],this.i=[1,0,this.i]);return e.children},ue.prototype.componentDidUpdate=ue.prototype.componentDidMount=function(){var e=this;this.l.forEach(function(t,r){ir(e,r,t)})};gr=typeof Symbol<"u"&&Symbol.for&&Symbol.for("react.element")||60103,Bo=/^(?:accent|alignment|arabic|baseline|cap|clip(?!PathU)|color|dominant|fill|flood|font|glyph(?!R)|horiz|image(!S)|letter|lighting|marker(?!H|W|U)|overline|paint|pointer|shape|stop|strikethrough|stroke|text(?!L)|transform|underline|unicode|units|v|vector|vert|word|writing|x(?!C))[A-Z]/,Fo=/^on(Ani|Tra|Tou|BeforeInp|Compo)/,Io=/[A-Z0-9]/g,ko=typeof document<"u",Vo=function(e){return(typeof Symbol<"u"&&typeof Symbol()=="symbol"?/fil|che|rad/:/fil|che|ra/).test(e)};V.prototype.isReactComponent={},["componentWillMount","componentWillReceiveProps","componentWillUpdate"].forEach(function(e){Object.defineProperty(V.prototype,e,{configurable:!0,get:function(){return this["UNSAFE_"+e]},set:function(t){Object.defineProperty(this,e,{configurable:!0,writable:!0,value:t})}})});sr=h.event;h.event=function(e){return sr&&(e=sr(e)),e.persist=Do,e.isPropagationStopped=Oo,e.isDefaultPrevented=Lo,e.nativeEvent=e};zo={enumerable:!1,configurable:!0,get:function(){return this.class}},ar=h.vnode;h.vnode=function(e){typeof e.type=="string"&&(function(t){var r=t.props,o=t.type,n={},i=o.indexOf("-")===-1;for(var s in r){var a=r[s];if(!(s==="value"&&"defaultValue"in r&&a==null||ko&&s==="children"&&o==="noscript"||s==="class"||s==="className")){var c=s.toLowerCase();s==="defaultValue"&&"value"in r&&r.value==null?s="value":s==="download"&&a===!0?a="":c==="translate"&&a==="no"?a=!1:c[0]==="o"&&c[1]==="n"?c==="ondoubleclick"?s="ondblclick":c!=="onchange"||o!=="input"&&o!=="textarea"||Vo(r.type)?c==="onfocus"?s="onfocusin":c==="onblur"?s="onfocusout":Fo.test(s)&&(s=c):c=s="oninput":i&&Bo.test(s)?s=s.replace(Io,"-$&").toLowerCase():a===null&&(a=void 0),c==="oninput"&&n[s=c]&&(s="oninputCapture"),n[s]=a}}o=="select"&&n.multiple&&Array.isArray(n.value)&&(n.value=W(r.children).forEach(function(u){u.props.selected=n.value.indexOf(u.props.value)!=-1})),o=="select"&&n.defaultValue!=null&&(n.value=W(r.children).forEach(function(u){u.props.selected=n.multiple?n.defaultValue.indexOf(u.props.value)!=-1:n.defaultValue==u.props.value})),r.class&&!r.className?(n.class=r.class,Object.defineProperty(n,"className",zo)):(r.className&&!r.class||r.class&&r.className)&&(n.class=n.className=r.className),t.props=n})(e),e.$$typeof=gr,ar&&ar(e)};lr=h.__r;h.__r=function(e){lr&&lr(e),ut=e.__c};ur=h.diffed;h.diffed=function(e){ur&&ur(e);var t=e.props,r=e.__e;r!=null&&e.type==="textarea"&&"value"in t&&t.value!==r.value&&(r.value=t.value==null?"":t.value),ut=null};br={ReactCurrentDispatcher:{current:{readContext:function(e){return ut.__n[e.__c].props.value},useCallback:Q,useContext:le,useDebugValue:Ae,useDeferredValue:st,useEffect:L,useId:Te,useImperativeHandle:Me,useInsertionEffect:lt,useLayoutEffect:J,useMemo:$,useReducer:he,useRef:G,useState:O,useSyncExternalStore:nt,useTransition:at}}},No="18.3.1";Pr=function(e,t){return e(t)},Ur=function(e,t){return e(t)},Mr=I,Ar=ve,Ho={useState:O,useId:Te,useReducer:he,useEffect:L,useLayoutEffect:J,useInsertionEffect:lt,useTransition:at,useDeferredValue:st,useSyncExternalStore:nt,startTransition:it,useRef:G,useImperativeHandle:Me,useMemo:$,useCallback:Q,useContext:le,useDebugValue:Ae,version:"18.3.1",Children:fr,render:vr,hydrate:xr,unmountComponentAtNode:Er,createPortal:hr,createElement:F,createContext:se,createFactory:yr,cloneElement:Rr,createRef:Pe,Fragment:I,isValidElement:ve,isElement:Ar,isFragment:Sr,isMemo:wr,findDOMNode:Cr,Component:V,PureComponent:Fe,memo:Ie,forwardRef:ke,flushSync:Ur,unstable_batchedUpdates:Pr,StrictMode:Mr,Suspense:ge,SuspenseList:ue,lazy:dr,__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED:br}});var Nr={};Ct(Nr,{Fragment:()=>I,jsx:()=>be,jsxAttr:()=>sn,jsxDEV:()=>be,jsxEscape:()=>zr,jsxTemplate:()=>on,jsxs:()=>be});function ht(e){if(e.length===0||Qo.test(e)===!1)return e;for(var t=0,r=0,o="",n="";r<e.length;r++){switch(e.charCodeAt(r)){case 34:n="&quot;";break;case 38:n="&amp;";break;case 60:n="&lt;";break;default:continue}r!==t&&(o+=e.slice(t,r)),o+=n,t=r+1}return r!==t&&(o+=e.slice(t,r)),o}function be(e,t,r,o,n,i){t||(t={});var s,a,c=t;if("ref"in c)for(a in c={},t)a=="ref"?s=t[a]:c[a]=t[a];var u={type:e,props:c,key:r,ref:s,__k:null,__:null,__b:0,__e:null,__c:null,constructor:void 0,__v:--tn,__i:-1,__u:0,__source:n,__self:i};if(typeof e=="function"&&(s=e.defaultProps))for(a in s)c[a]===void 0&&(c[a]=s[a]);return h.vnode&&h.vnode(u),u}function on(e){var t=be(I,{tpl:e,exprs:[].slice.call(arguments,1)});return t.key=t.__v,t}function sn(e,t){if(h.attr){var r=h.attr(e,t);if(typeof r=="string")return r}if(t=(function(c){return c!==null&&typeof c=="object"&&typeof c.valueOf=="function"?c.valueOf():c})(t),e==="ref"||e==="key")return"";if(e==="style"&&typeof t=="object"){var o="";for(var n in t){var i=t[n];if(i!=null&&i!==""){var s=n[0]=="-"?n:Lr[n]||(Lr[n]=n.replace(nn,"-$&").toLowerCase()),a=";";typeof i!="number"||s.startsWith("--")||en.test(s)||(a="px;"),o=o+s+":"+i+a}}return e+'="'+ht(o)+'"'}return t==null||t===!1||typeof t=="function"||typeof t=="object"?"":t===!0?e:e+'="'+ht(""+t)+'"'}function zr(e){if(e==null||typeof e=="boolean"||typeof e=="function")return null;if(typeof e=="object"){if(e.constructor===void 0)return e;if(rn(e)){for(var t=0;t<e.length;t++)e[t]=zr(e[t]);return e}}return ht(""+e)}var Qo,en,tn,rn,Lr,nn,Le=Re(()=>{X();X();Qo=/["&<]/;en=/acit|ex(?:s|g|n|p|$)|rph|grid|ows|mnc|ntw|ine[ch]|zoo|^ord|itera/i,tn=0,rn=Array.isArray;Lr={},nn=/[A-Z]/g});var gt=vo((Hn,Hr)=>{re();Hr.exports=(Le(),Mt(Nr))});re();var Tr=`#version 300 es
precision mediump float;

layout(location = 0) in vec4 a_position;

uniform vec2 u_resolution;
uniform float u_pixelRatio;
uniform float u_imageAspectRatio;
uniform float u_originX;
uniform float u_originY;
uniform float u_worldWidth;
uniform float u_worldHeight;
uniform float u_fit;
uniform float u_scale;
uniform float u_rotation;
uniform float u_offsetX;
uniform float u_offsetY;

out vec2 v_objectUV;
out vec2 v_objectBoxSize;
out vec2 v_responsiveUV;
out vec2 v_responsiveBoxGivenSize;
out vec2 v_patternUV;
out vec2 v_patternBoxSize;
out vec2 v_imageUV;

vec3 getBoxSize(float boxRatio, vec2 givenBoxSize) {
  vec2 box = vec2(0.);
  // fit = none
  box.x = boxRatio * min(givenBoxSize.x / boxRatio, givenBoxSize.y);
  float noFitBoxWidth = box.x;
  if (u_fit == 1.) { // fit = contain
    box.x = boxRatio * min(u_resolution.x / boxRatio, u_resolution.y);
  } else if (u_fit == 2.) { // fit = cover
    box.x = boxRatio * max(u_resolution.x / boxRatio, u_resolution.y);
  }
  box.y = box.x / boxRatio;
  return vec3(box, noFitBoxWidth);
}

void main() {
  gl_Position = a_position;

  vec2 uv = gl_Position.xy * .5;
  vec2 boxOrigin = vec2(.5 - u_originX, u_originY - .5);
  vec2 givenBoxSize = vec2(u_worldWidth, u_worldHeight);
  givenBoxSize = max(givenBoxSize, vec2(1.)) * u_pixelRatio;
  float r = u_rotation * 3.14159265358979323846 / 180.;
  mat2 graphicRotation = mat2(cos(r), sin(r), -sin(r), cos(r));
  vec2 graphicOffset = vec2(-u_offsetX, u_offsetY);


  // ===================================================

  float fixedRatio = 1.;
  vec2 fixedRatioBoxGivenSize = vec2(
  (u_worldWidth == 0.) ? u_resolution.x : givenBoxSize.x,
  (u_worldHeight == 0.) ? u_resolution.y : givenBoxSize.y
  );

  v_objectBoxSize = getBoxSize(fixedRatio, fixedRatioBoxGivenSize).xy;
  vec2 objectWorldScale = u_resolution.xy / v_objectBoxSize;

  v_objectUV = uv;
  v_objectUV *= objectWorldScale;
  v_objectUV += boxOrigin * (objectWorldScale - 1.);
  v_objectUV += graphicOffset;
  v_objectUV /= u_scale;
  v_objectUV = graphicRotation * v_objectUV;

  // ===================================================

  v_responsiveBoxGivenSize = vec2(
  (u_worldWidth == 0.) ? u_resolution.x : givenBoxSize.x,
  (u_worldHeight == 0.) ? u_resolution.y : givenBoxSize.y
  );
  float responsiveRatio = v_responsiveBoxGivenSize.x / v_responsiveBoxGivenSize.y;
  vec2 responsiveBoxSize = getBoxSize(responsiveRatio, v_responsiveBoxGivenSize).xy;
  vec2 responsiveBoxScale = u_resolution.xy / responsiveBoxSize;

  #ifdef ADD_HELPERS
  v_responsiveHelperBox = uv;
  v_responsiveHelperBox *= responsiveBoxScale;
  v_responsiveHelperBox += boxOrigin * (responsiveBoxScale - 1.);
  #endif

  v_responsiveUV = uv;
  v_responsiveUV *= responsiveBoxScale;
  v_responsiveUV += boxOrigin * (responsiveBoxScale - 1.);
  v_responsiveUV += graphicOffset;
  v_responsiveUV /= u_scale;
  v_responsiveUV.x *= responsiveRatio;
  v_responsiveUV = graphicRotation * v_responsiveUV;
  v_responsiveUV.x /= responsiveRatio;

  // ===================================================

  float patternBoxRatio = givenBoxSize.x / givenBoxSize.y;
  vec2 patternBoxGivenSize = vec2(
  (u_worldWidth == 0.) ? u_resolution.x : givenBoxSize.x,
  (u_worldHeight == 0.) ? u_resolution.y : givenBoxSize.y
  );
  patternBoxRatio = patternBoxGivenSize.x / patternBoxGivenSize.y;

  vec3 boxSizeData = getBoxSize(patternBoxRatio, patternBoxGivenSize);
  v_patternBoxSize = boxSizeData.xy;
  float patternBoxNoFitBoxWidth = boxSizeData.z;
  vec2 patternBoxScale = u_resolution.xy / v_patternBoxSize;

  v_patternUV = uv;
  v_patternUV += graphicOffset / patternBoxScale;
  v_patternUV += boxOrigin;
  v_patternUV -= boxOrigin / patternBoxScale;
  v_patternUV *= u_resolution.xy;
  v_patternUV /= u_pixelRatio;
  if (u_fit > 0.) {
    v_patternUV *= (patternBoxNoFitBoxWidth / v_patternBoxSize.x);
  }
  v_patternUV /= u_scale;
  v_patternUV = graphicRotation * v_patternUV;
  v_patternUV += boxOrigin / patternBoxScale;
  v_patternUV -= boxOrigin;
  // x100 is a default multiplier between vertex and fragmant shaders
  // we use it to avoid UV presision issues
  v_patternUV *= .01;

  // ===================================================

  vec2 imageBoxSize;
  if (u_fit == 1.) { // contain
    imageBoxSize.x = min(u_resolution.x / u_imageAspectRatio, u_resolution.y) * u_imageAspectRatio;
  } else if (u_fit == 2.) { // cover
    imageBoxSize.x = max(u_resolution.x / u_imageAspectRatio, u_resolution.y) * u_imageAspectRatio;
  } else {
    imageBoxSize.x = min(10.0, 10.0 / u_imageAspectRatio * u_imageAspectRatio);
  }
  imageBoxSize.y = imageBoxSize.x / u_imageAspectRatio;
  vec2 imageBoxScale = u_resolution.xy / imageBoxSize;

  v_imageUV = uv;
  v_imageUV *= imageBoxScale;
  v_imageUV += boxOrigin * (imageBoxScale - 1.);
  v_imageUV += graphicOffset;
  v_imageUV /= u_scale;
  v_imageUV.x *= u_imageAspectRatio;
  v_imageUV = graphicRotation * v_imageUV;
  v_imageUV.x /= u_imageAspectRatio;

  v_imageUV += .5;
  v_imageUV.y = 1. - v_imageUV.y;
}`;var Br=1920*1080*4,xe=class{parentElement;canvasElement;gl;program=null;uniformLocations={};fragmentShader;rafId=null;lastRenderTime=0;currentFrame=0;speed=0;currentSpeed=0;providedUniforms;mipmaps=[];hasBeenDisposed=!1;resolutionChanged=!0;textures=new Map;minPixelRatio;maxPixelCount;isSafari=$o();uniformCache={};textureUnitMap=new Map;ownerDocument;constructor(t,r,o,n,i=0,s=0,a=2,c=Br,u=[]){if(t?.nodeType===1)this.parentElement=t;else throw new Error("Paper Shaders: parent element must be an HTMLElement");if(this.ownerDocument=t.ownerDocument,!this.ownerDocument.querySelector("style[data-paper-shader]")){let _=this.ownerDocument.createElement("style");_.innerHTML=Go,_.setAttribute("data-paper-shader",""),this.ownerDocument.head.prepend(_)}let p=this.ownerDocument.createElement("canvas");this.canvasElement=p,this.parentElement.prepend(p),this.fragmentShader=r,this.providedUniforms=o,this.mipmaps=u,this.currentFrame=s,this.minPixelRatio=a,this.maxPixelCount=c;let l=p.getContext("webgl2",{antialias:!1,depth:!1,stencil:!1,...n});if(!l)throw new Error("Paper Shaders: WebGL is not supported in this browser");this.gl=l,this.gl.pixelStorei(this.gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!0),this.initProgram(),this.setupPositionAttribute(),this.setupUniforms(),this.setUniformValues(this.providedUniforms),this.setupResizeObserver(),visualViewport?.addEventListener("resize",this.handleVisualViewportChange),this.setupIntersectionObserver(),this.setSpeed(i),this.parentElement.setAttribute("data-paper-shader",""),this.parentElement.paperShaderMount=this,this.ownerDocument.addEventListener("visibilitychange",this.handleDocumentVisibilityChange)}initProgram=()=>{let t=Wo(this.gl,Tr,this.fragmentShader);t&&(this.program=t,this.gl.useProgram(t))};setupPositionAttribute=()=>{let t=this.gl.getAttribLocation(this.program,"a_position"),r=this.gl.createBuffer();this.gl.bindBuffer(this.gl.ARRAY_BUFFER,r);let o=[-1,-1,1,-1,-1,1,-1,1,1,-1,1,1];this.gl.bufferData(this.gl.ARRAY_BUFFER,new Float32Array(o),this.gl.STATIC_DRAW),this.gl.enableVertexAttribArray(t),this.gl.vertexAttribPointer(t,2,this.gl.FLOAT,!1,0,0)};setupUniforms=()=>{let t={u_time:this.gl.getUniformLocation(this.program,"u_time"),u_pixelRatio:this.gl.getUniformLocation(this.program,"u_pixelRatio"),u_resolution:this.gl.getUniformLocation(this.program,"u_resolution")};Object.entries(this.providedUniforms).forEach(([r,o])=>{if(t[r]=this.gl.getUniformLocation(this.program,r),o instanceof HTMLImageElement){let n=`${r}AspectRatio`;t[n]=this.gl.getUniformLocation(this.program,n)}}),this.uniformLocations=t};renderScale=1;parentWidth=0;parentHeight=0;parentDevicePixelWidth=0;parentDevicePixelHeight=0;devicePixelsSupported=!1;intersectionObserver=null;isInViewport=!0;resizeObserver=null;setupResizeObserver=()=>{this.resizeObserver=new ResizeObserver(([t])=>{if(t?.borderBoxSize[0]){let r=t.devicePixelContentBoxSize?.[0];r!==void 0&&(this.devicePixelsSupported=!0,this.parentDevicePixelWidth=r.inlineSize,this.parentDevicePixelHeight=r.blockSize),this.parentWidth=t.borderBoxSize[0].inlineSize,this.parentHeight=t.borderBoxSize[0].blockSize}this.handleResize()}),this.resizeObserver.observe(this.canvasElement)};setupIntersectionObserver=()=>{let t=this.ownerDocument.defaultView;t?.IntersectionObserver&&(this.intersectionObserver=new t.IntersectionObserver(([r])=>{this.isInViewport=r?.isIntersecting??!0,this.updateCurrentSpeed()}),this.intersectionObserver.observe(this.parentElement))};handleVisualViewportChange=()=>{this.resizeObserver?.disconnect(),this.setupResizeObserver()};handleResize=()=>{let t=0,r=0,o=Math.max(1,window.devicePixelRatio),n=visualViewport?.scale??1;if(this.devicePixelsSupported){let p=Math.max(1,this.minPixelRatio/o);t=this.parentDevicePixelWidth*p*n,r=this.parentDevicePixelHeight*p*n}else{let p=Math.max(o,this.minPixelRatio)*n;if(this.isSafari){let l=jo(this.ownerDocument);p*=Math.max(1,l)}t=Math.round(this.parentWidth)*p,r=Math.round(this.parentHeight)*p}let i=Math.sqrt(this.maxPixelCount)/Math.sqrt(t*r),s=Math.min(1,i),a=Math.round(t*s),c=Math.round(r*s),u=a/Math.round(this.parentWidth);(this.canvasElement.width!==a||this.canvasElement.height!==c||this.renderScale!==u)&&(this.renderScale=u,this.canvasElement.width=a,this.canvasElement.height=c,this.resolutionChanged=!0,this.gl.viewport(0,0,this.gl.canvas.width,this.gl.canvas.height),this.render(performance.now()))};render=t=>{if(this.hasBeenDisposed)return;if(this.program===null){console.warn("Tried to render before program or gl was initialized");return}let r=t-this.lastRenderTime;this.lastRenderTime=t,this.currentSpeed!==0&&(this.currentFrame+=r*this.currentSpeed),this.gl.clear(this.gl.COLOR_BUFFER_BIT),this.gl.uniform1f(this.uniformLocations.u_time,this.currentFrame*.001),this.resolutionChanged&&(this.gl.uniform2f(this.uniformLocations.u_resolution,this.gl.canvas.width,this.gl.canvas.height),this.gl.uniform1f(this.uniformLocations.u_pixelRatio,this.renderScale),this.resolutionChanged=!1),this.gl.drawArrays(this.gl.TRIANGLES,0,6),this.currentSpeed!==0?this.requestRender():this.rafId=null};requestRender=()=>{this.rafId!==null&&cancelAnimationFrame(this.rafId),this.rafId=requestAnimationFrame(this.render)};setTextureUniform=(t,r)=>{if(!r.complete||r.naturalWidth===0)throw new Error(`Paper Shaders: image for uniform ${t} must be fully loaded`);let{texture:o,textureUnit:n}=this.createTexture(t);this.gl.texImage2D(this.gl.TEXTURE_2D,0,this.gl.RGBA,this.gl.RGBA,this.gl.UNSIGNED_BYTE,r),this.mipmaps.includes(t)&&(this.gl.generateMipmap(this.gl.TEXTURE_2D),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MIN_FILTER,this.gl.LINEAR_MIPMAP_LINEAR));let i=this.gl.getError();if(i!==this.gl.NO_ERROR||o===null){console.error("Paper Shaders: WebGL error when uploading texture:",i);return}this.textures.set(t,o);let s=this.uniformLocations[t];if(s){this.gl.uniform1i(s,n);let a=`${t}AspectRatio`,c=this.uniformLocations[a];if(c){let u=r.naturalWidth/r.naturalHeight;this.gl.uniform1f(c,u)}}};createTexture=t=>{let r=this.textures.get(t);r&&this.gl.deleteTexture(r),this.textureUnitMap.has(t)||this.textureUnitMap.set(t,this.textureUnitMap.size);let o=this.textureUnitMap.get(t);this.gl.activeTexture(this.gl.TEXTURE0+o);let n=this.gl.createTexture();return this.gl.bindTexture(this.gl.TEXTURE_2D,n),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_WRAP_S,this.gl.CLAMP_TO_EDGE),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_WRAP_T,this.gl.CLAMP_TO_EDGE),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MIN_FILTER,this.gl.LINEAR),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MAG_FILTER,this.gl.LINEAR),{texture:n,textureUnit:o}};areUniformValuesEqual=(t,r)=>t===r?!0:Array.isArray(t)&&Array.isArray(r)&&t.length===r.length?t.every((o,n)=>this.areUniformValuesEqual(o,r[n])):!1;setUniformValues=t=>{Object.entries(t).forEach(([r,o])=>{let n=o;if(o instanceof HTMLImageElement&&(n=`${o.src.slice(0,200)}|${o.naturalWidth}x${o.naturalHeight}`),this.areUniformValuesEqual(this.uniformCache[r],n))return;this.uniformCache[r]=n;let i=this.uniformLocations[r];if(!i){console.warn(`Uniform location for ${r} not found`);return}if(o instanceof HTMLImageElement)this.setTextureUniform(r,o);else if(Array.isArray(o)){let s=null,a=null;if(o[0]!==void 0&&Array.isArray(o[0])){let c=o[0].length;if(o.every(u=>u.length===c))s=o.flat(),a=c;else{console.warn(`All child arrays must be the same length for ${r}`);return}}else s=o,a=s.length;switch(a){case 2:this.gl.uniform2fv(i,s);break;case 3:this.gl.uniform3fv(i,s);break;case 4:this.gl.uniform4fv(i,s);break;case 9:this.gl.uniformMatrix3fv(i,!1,s);break;case 16:this.gl.uniformMatrix4fv(i,!1,s);break;default:console.warn(`Unsupported uniform array length: ${a}`)}}else typeof o=="number"?this.gl.uniform1f(i,o):typeof o=="boolean"?this.gl.uniform1i(i,o?1:0):console.warn(`Unsupported uniform type for ${r}: ${typeof o}`)})};getCurrentFrame=()=>this.currentFrame;setFrame=t=>{this.currentFrame=t,this.lastRenderTime=performance.now(),this.renderUnlessAnimating()};setSpeed=(t=1)=>{this.speed=t,this.updateCurrentSpeed()};updateCurrentSpeed=()=>{this.setCurrentSpeed(this.ownerDocument.hidden||!this.isInViewport?0:this.speed)};setCurrentSpeed=t=>{this.currentSpeed=t,this.rafId===null&&t!==0&&(this.lastRenderTime=performance.now(),this.rafId=requestAnimationFrame(this.render)),this.rafId!==null&&t===0&&(cancelAnimationFrame(this.rafId),this.rafId=null)};setMaxPixelCount=(t=Br)=>{this.maxPixelCount=t,this.handleResize()};setMinPixelRatio=(t=2)=>{this.minPixelRatio=t,this.handleResize()};setUniforms=t=>{this.setUniformValues(t),this.providedUniforms={...this.providedUniforms,...t},this.renderUnlessAnimating()};renderUnlessAnimating=()=>{this.rafId===null&&this.render(performance.now())};handleDocumentVisibilityChange=()=>{this.updateCurrentSpeed()};dispose=()=>{this.hasBeenDisposed=!0,this.rafId!==null&&(cancelAnimationFrame(this.rafId),this.rafId=null),this.gl&&this.program&&(this.textures.forEach(t=>{this.gl.deleteTexture(t)}),this.textures.clear(),this.gl.deleteProgram(this.program),this.program=null,this.gl.bindBuffer(this.gl.ARRAY_BUFFER,null),this.gl.bindBuffer(this.gl.ELEMENT_ARRAY_BUFFER,null),this.gl.bindRenderbuffer(this.gl.RENDERBUFFER,null),this.gl.bindFramebuffer(this.gl.FRAMEBUFFER,null),this.gl.getError()),this.gl.getExtension("WEBGL_lose_context")?.loseContext(),this.resizeObserver&&(this.resizeObserver.disconnect(),this.resizeObserver=null),this.intersectionObserver&&(this.intersectionObserver.disconnect(),this.intersectionObserver=null),visualViewport?.removeEventListener("resize",this.handleVisualViewportChange),this.ownerDocument.removeEventListener("visibilitychange",this.handleDocumentVisibilityChange),this.uniformLocations={},this.canvasElement.remove(),delete this.parentElement.paperShaderMount}};function Fr(e,t,r){let o=e.createShader(t);return o?(e.shaderSource(o,r),e.compileShader(o),e.getShaderParameter(o,e.COMPILE_STATUS)?o:(console.error("An error occurred compiling the shaders: "+e.getShaderInfoLog(o)),e.deleteShader(o),null)):null}function Wo(e,t,r){let o=e.getShaderPrecisionFormat(e.FRAGMENT_SHADER,e.MEDIUM_FLOAT),n=o?o.precision:null;n&&n<23&&(t=t.replace(/precision\s+(lowp|mediump)\s+float;/g,"precision highp float;"),r=r.replace(/precision\s+(lowp|mediump)\s+float/g,"precision highp float").replace(/\b(uniform|varying|attribute)\s+(lowp|mediump)\s+(\w+)/g,"$1 highp $3"));let i=Fr(e,e.VERTEX_SHADER,t),s=Fr(e,e.FRAGMENT_SHADER,r);if(!i||!s)return null;let a=e.createProgram();return a?(e.attachShader(a,i),e.attachShader(a,s),e.linkProgram(a),e.getProgramParameter(a,e.LINK_STATUS)?(e.detachShader(a,i),e.detachShader(a,s),e.deleteShader(i),e.deleteShader(s),a):(console.error("Unable to initialize the shader program: "+e.getProgramInfoLog(a)),e.deleteProgram(a),e.deleteShader(i),e.deleteShader(s),null)):null}var Go=`@layer paper-shaders {
  :where([data-paper-shader]) {
    isolation: isolate;
    position: relative;

    & > canvas {
      contain: strict;
      display: block;
      position: absolute;
      inset: 0;
      z-index: -1;
      width: 100%;
      height: 100%;
      border-radius: inherit;
      corner-shape: inherit;
    }
  }
}`;function $o(){let e=navigator.userAgent.toLowerCase();return e.includes("safari")&&!e.includes("chrome")&&!e.includes("android")}function jo(e){let t=visualViewport?.scale??1,r=visualViewport?.width??window.innerWidth,o=window.innerWidth-e.documentElement.clientWidth,n=t*r+o,i=outerWidth/n,s=Math.round(100*i);return s%5===0?s/100:s===33?1/3:s===67?2/3:s===133?4/3:i}var ce={fit:"contain",scale:1,rotation:0,offsetX:0,offsetY:0,originX:.5,originY:.5,worldWidth:0,worldHeight:0};var ft={none:0,contain:1,cover:2};var Ir=`
#define TWO_PI 6.28318530718
#define PI 3.14159265358979323846
`,kr=`
vec2 rotate(vec2 uv, float th) {
  return mat2(cos(th), sin(th), -sin(th), cos(th)) * uv;
}
`;var Vr=`
  color += 1. / 256. * (fract(sin(dot(.014 * gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453123) - .5);
`,Dr=`
vec3 permute(vec3 x) { return mod(((x * 34.0) + 1.0) * x, 289.0); }
float snoise(vec2 v) {
  const vec4 C = vec4(0.211324865405187, 0.366025403784439,
    -0.577350269189626, 0.024390243902439);
  vec2 i = floor(v + dot(v, C.yy));
  vec2 x0 = v - i + dot(i, C.xx);
  vec2 i1;
  i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
  vec4 x12 = x0.xyxy + C.xxzz;
  x12.xy -= i1;
  i = mod(i, 289.0);
  vec3 p = permute(permute(i.y + vec3(0.0, i1.y, 1.0))
    + i.x + vec3(0.0, i1.x, 1.0));
  vec3 m = max(0.5 - vec3(dot(x0, x0), dot(x12.xy, x12.xy),
      dot(x12.zw, x12.zw)), 0.0);
  m = m * m;
  m = m * m;
  vec3 x = 2.0 * fract(p * C.www) - 1.0;
  vec3 h = abs(x) - 0.5;
  vec3 ox = floor(x + 0.5);
  vec3 a0 = x - ox;
  m *= 1.79284291400159 - 0.85373472095314 * (a0 * a0 + h * h);
  vec3 g;
  g.x = a0.x * x0.x + h.x * x0.y;
  g.yz = a0.yz * x12.xz + h.yz * x12.yw;
  return 130.0 * dot(m, g);
}
`;var pt=`#version 300 es
precision mediump float;

uniform sampler2D u_image;

uniform vec2 u_resolution;
uniform float u_time;

uniform vec4 u_colorBack;
uniform vec4 u_colorTint;

uniform float u_softness;
uniform float u_repetition;
uniform float u_shiftRed;
uniform float u_shiftBlue;
uniform float u_distortion;
uniform float u_contour;
uniform float u_angle;

uniform float u_shape;
uniform bool u_isImage;

in vec2 v_objectUV;
in vec2 v_responsiveUV;
in vec2 v_responsiveBoxGivenSize;
in vec2 v_imageUV;

out vec4 fragColor;

${Ir}
${kr}
${Dr}

float getColorChanges(float c1, float c2, float stripe_p, vec3 w, float blur, float bump, float tint) {

  float ch = mix(c2, c1, smoothstep(.0, 2. * blur, stripe_p));

  float border = w[0];
  ch = mix(ch, c2, smoothstep(border, border + 2. * blur, stripe_p));

  if (u_isImage == true) {
    bump = smoothstep(.2, .8, bump);
  }
  border = w[0] + .4 * (1. - bump) * w[1];
  ch = mix(ch, c1, smoothstep(border, border + 2. * blur, stripe_p));

  border = w[0] + .5 * (1. - bump) * w[1];
  ch = mix(ch, c2, smoothstep(border, border + 2. * blur, stripe_p));

  border = w[0] + w[1];
  ch = mix(ch, c1, smoothstep(border, border + 2. * blur, stripe_p));

  float gradient_t = (stripe_p - w[0] - w[1]) / w[2];
  float gradient = mix(c1, c2, smoothstep(0., 1., gradient_t));
  ch = mix(ch, gradient, smoothstep(border, border + .5 * blur, stripe_p));

  // Tint color is applied with color burn blending
  ch = mix(ch, 1. - min(1., (1. - ch) / max(tint, 0.0001)), u_colorTint.a);
  return ch;
}

float getImgFrame(vec2 uv, float th) {
  float frame = 1.;
  frame *= smoothstep(0., th, uv.y);
  frame *= 1.0 - smoothstep(1. - th, 1., uv.y);
  frame *= smoothstep(0., th, uv.x);
  frame *= 1.0 - smoothstep(1. - th, 1., uv.x);
  return frame;
}

float blurEdge3x3(sampler2D tex, vec2 uv, vec2 dudx, vec2 dudy, float radius, float centerSample) {
  vec2 texel = 1.0 / vec2(textureSize(tex, 0));
  vec2 r = radius * texel;

  float w1 = 1.0, w2 = 2.0, w4 = 4.0;
  float norm = 16.0;
  float sum = w4 * centerSample;

  sum += w2 * textureGrad(tex, uv + vec2(0.0, -r.y), dudx, dudy).r;
  sum += w2 * textureGrad(tex, uv + vec2(0.0, r.y), dudx, dudy).r;
  sum += w2 * textureGrad(tex, uv + vec2(-r.x, 0.0), dudx, dudy).r;
  sum += w2 * textureGrad(tex, uv + vec2(r.x, 0.0), dudx, dudy).r;

  sum += w1 * textureGrad(tex, uv + vec2(-r.x, -r.y), dudx, dudy).r;
  sum += w1 * textureGrad(tex, uv + vec2(r.x, -r.y), dudx, dudy).r;
  sum += w1 * textureGrad(tex, uv + vec2(-r.x, r.y), dudx, dudy).r;
  sum += w1 * textureGrad(tex, uv + vec2(r.x, r.y), dudx, dudy).r;

  return sum / norm;
}

float lst(float edge0, float edge1, float x) {
  return clamp((x - edge0) / (edge1 - edge0), 0.0, 1.0);
}

void main() {

  const float firstFrameOffset = 2.8;
  float t = .3 * (u_time + firstFrameOffset);

  vec2 uv = v_imageUV;
  vec2 dudx = dFdx(v_imageUV);
  vec2 dudy = dFdy(v_imageUV);
  vec4 img = textureGrad(u_image, uv, dudx, dudy);

  if (u_isImage == false) {
    uv = v_objectUV + .5;
    uv.y = 1. - uv.y;
  }

  float cycleWidth = u_repetition;
  float edge = 0.;
  float contOffset = 1.;

  vec2 rotatedUV = uv - vec2(.5);
  float angle = (-u_angle + 70.) * PI / 180.;
  float cosA = cos(angle);
  float sinA = sin(angle);
  rotatedUV = vec2(
  rotatedUV.x * cosA - rotatedUV.y * sinA,
  rotatedUV.x * sinA + rotatedUV.y * cosA
  ) + vec2(.5);

  // u_contour is applied in 2 separate ranges:
  // - 0 to .4 sets the edge hardness, saturated above .4 (both branches below)
  // - .5 to 1 warps the stripes direction along the edges, inactive below .5 (see u_contour range 2)
  if (u_isImage == true) {
    float edgeRaw = img.r;
    edge = blurEdge3x3(u_image, uv, dudx, dudy, 6., edgeRaw);
    edge = pow(edge, 1.6);
    edge *= mix(0.0, 1.0, smoothstep(0.0, 0.4, u_contour));
  } else {
    if (u_shape < 1.) {
      // full-fill on canvas
      vec2 borderUV = v_responsiveUV + .5;
      float ratio = v_responsiveBoxGivenSize.x / v_responsiveBoxGivenSize.y;
      vec2 mask = min(borderUV, 1. - borderUV);
      vec2 pixel_thickness = min(250. / v_responsiveBoxGivenSize, vec2(.5));
      float maskX = smoothstep(0.0, pixel_thickness.x, mask.x);
      float maskY = smoothstep(0.0, pixel_thickness.y, mask.y);
      maskX = pow(maskX, .25);
      maskY = pow(maskY, .25);
      edge = clamp(1. - maskX * maskY, 0., 1.);

      uv = v_responsiveUV;
      if (ratio > 1.) {
        uv.y /= ratio;
      } else {
        uv.x *= ratio;
      }
      uv += .5;
      uv.y = 1. - uv.y;

      cycleWidth *= 2.;
      contOffset = 1.5;

    } else if (u_shape < 2.) {
      // circle
      vec2 shapeUV = uv - .5;
      shapeUV *= .67;
      edge = pow(clamp(3. * length(shapeUV), 0., 1.), 18.);
    } else if (u_shape < 3.) {
      // daisy
      vec2 shapeUV = uv - .5;
      shapeUV *= 1.68;

      float r = length(shapeUV) * 2.;
      float a = atan(shapeUV.y, shapeUV.x) + .2;
      r *= (1. + .05 * sin(3. * a + 2. * t));
      float f = abs(cos(a * 3.));
      edge = smoothstep(f, f + .7, r);
      edge *= edge;

      uv *= .8;
      cycleWidth *= 1.6;

    } else if (u_shape < 4.) {
      // diamond
      vec2 shapeUV = uv - .5;
      shapeUV = rotate(shapeUV, .25 * PI);
      shapeUV *= 1.42;
      shapeUV += .5;
      vec2 mask = min(shapeUV, 1. - shapeUV);
      vec2 pixel_thickness = vec2(.15);
      float maskX = smoothstep(0.0, pixel_thickness.x, mask.x);
      float maskY = smoothstep(0.0, pixel_thickness.y, mask.y);
      maskX = pow(maskX, .25);
      maskY = pow(maskY, .25);
      edge = clamp(1. - maskX * maskY, 0., 1.);
    } else if (u_shape < 5.) {
      // metaballs
      vec2 shapeUV = uv - .5;
      shapeUV *= 1.3;
      edge = 0.;
      for (int i = 0; i < 5; i++) {
        float fi = float(i);
        float speed = 1.5 + 2./3. * sin(fi * 12.345);
        float angle = -fi * 1.5;
        vec2 dir1 = vec2(cos(angle), sin(angle));
        vec2 dir2 = vec2(cos(angle + 1.57), sin(angle + 1.));
        vec2 traj = .4 * (dir1 * sin(t * speed + fi * 1.23) + dir2 * cos(t * (speed * 0.7) + fi * 2.17));
        float d = length(shapeUV + traj);
        edge += pow(1.0 - clamp(d, 0.0, 1.0), 4.0);
      }
      edge = 1. - smoothstep(.65, .9, edge);
      edge = pow(edge, 4.);
    }

    edge = mix(smoothstep(.9 - 2. * fwidth(edge), .9, edge), edge, smoothstep(0.0, 0.4, u_contour));

  }

  float opacity = 0.;
  if (u_isImage == true) {
    opacity = img.g;
    float frame = getImgFrame(v_imageUV, 0.);
    opacity *= frame;
  } else {
    opacity = 1. - smoothstep(.9 - 2. * fwidth(edge), .9, edge);
    if (u_shape < 2.) {
      edge = 1.2 * edge;
    } else if (u_shape < 5.) {
      edge = 1.8 * pow(edge, 1.5);
    }
  }

  float diagBLtoTR = rotatedUV.x - rotatedUV.y;
  float diagTLtoBR = rotatedUV.x + rotatedUV.y;

  vec3 color = vec3(0.);
  vec3 color1 = vec3(.98, 0.98, 1.);
  vec3 color2 = vec3(.1, .1, .1 + .1 * smoothstep(.7, 1.3, diagTLtoBR));

  vec2 grad_uv = uv - .5;

  float dist = length(grad_uv + vec2(0., .2 * diagBLtoTR));
  grad_uv = rotate(grad_uv, (.25 - .2 * diagBLtoTR) * PI);
  float direction = grad_uv.x;

  float bump = pow(1.8 * dist, 1.2);
  bump = 1. - bump;
  bump *= pow(uv.y, .3);


  float thin_strip_1_ratio = .12 / cycleWidth * (1. - .4 * bump);
  float thin_strip_2_ratio = .07 / cycleWidth * (1. + .4 * bump);
  float wide_strip_ratio = (1. - thin_strip_1_ratio - thin_strip_2_ratio);

  float thin_strip_1_width = cycleWidth * thin_strip_1_ratio;
  float thin_strip_2_width = cycleWidth * thin_strip_2_ratio;

  float noise = snoise(uv - t);

  edge += (1. - edge) * u_distortion * noise;

  direction += diagBLtoTR;
  direction -= 2. * noise * diagBLtoTR * (smoothstep(0., 1., edge) * (1.0 - smoothstep(0., 1., edge)));
  // u_contour range 2
  direction *= mix(1., 1. - edge, smoothstep(.5, 1., u_contour));
  direction -= 1.7 * edge * smoothstep(.5, 1., u_contour);
  direction += .2 * pow(u_contour, 4.) * (1.0 - smoothstep(0., 1., edge));

  bump *= clamp(pow(uv.y, .1), .3, 1.);
  direction *= (.1 + (1.1 - edge) * bump);

  direction *= (.4 + .6 * (1.0 - smoothstep(.5, 1., edge)));
  direction += .18 * (smoothstep(.1, .2, uv.y) * (1.0 - smoothstep(.2, .4, uv.y)));
  direction += .03 * (smoothstep(.1, .2, 1. - uv.y) * (1.0 - smoothstep(.2, .4, 1. - uv.y)));

  direction *= (.5 + .5 * pow(uv.y, 2.));
  direction *= cycleWidth;
  direction -= t;


  float colorDispersion = (1. - bump);
  colorDispersion = clamp(colorDispersion, 0., 1.);
  float dispersionRed = colorDispersion;
  dispersionRed += .03 * bump * noise;
  dispersionRed += 5. * (smoothstep(-.1, .2, uv.y) * (1.0 - smoothstep(.1, .5, uv.y))) * (smoothstep(.4, .6, bump) * (1.0 - smoothstep(.4, 1., bump)));
  dispersionRed -= diagBLtoTR;

  float dispersionBlue = colorDispersion;
  dispersionBlue *= 1.3;
  dispersionBlue += (smoothstep(0., .4, uv.y) * (1.0 - smoothstep(.1, .8, uv.y))) * (smoothstep(.4, .6, bump) * (1.0 - smoothstep(.4, .8, bump)));
  dispersionBlue -= .2 * edge;

  dispersionRed *= (u_shiftRed / 20.);
  dispersionBlue *= (u_shiftBlue / 20.);

  float blur = 0.;
  float rExtraBlur = 0.;
  float gExtraBlur = 0.;
  if (u_isImage == true) {
    float softness = 0.05 * u_softness;
    blur = softness + .5 * smoothstep(1., 10., u_repetition) * smoothstep(.0, 1., edge);
    float smallCanvasT = 1.0 - smoothstep(100., 500., min(u_resolution.x, u_resolution.y));
    blur += smallCanvasT * smoothstep(.0, 1., edge);
    rExtraBlur = softness * (0.05 + .1 * (u_shiftRed / 20.) * bump);
    gExtraBlur = softness * 0.05 / max(0.001, abs(1. - diagBLtoTR));
  } else {
    blur = u_softness / 15.;
  }

  vec3 w = vec3(thin_strip_1_width, thin_strip_2_width, wide_strip_ratio);
  w[1] -= .02 * smoothstep(.0, 1., edge + bump);
  float stripe_r = fract(direction + dispersionRed);
  float r = getColorChanges(color1.r, color2.r, stripe_r, w, blur + fwidth(stripe_r) + rExtraBlur, bump, u_colorTint.r);
  float stripe_g = fract(direction);
  float g = getColorChanges(color1.g, color2.g, stripe_g, w, blur + fwidth(stripe_g) + gExtraBlur, bump, u_colorTint.g);
  float stripe_b = fract(direction - dispersionBlue);
  float b = getColorChanges(color1.b, color2.b, stripe_b, w, blur + fwidth(stripe_b), bump, u_colorTint.b);

  color = vec3(r, g, b);
  color *= opacity;

  vec3 bgColor = u_colorBack.rgb * u_colorBack.a;
  color = color + bgColor * (1. - opacity);
  opacity = opacity + u_colorBack.a * (1. - opacity);

  ${Vr}

  fragColor = vec4(color, opacity);
}
`,oe={measurePerformance:!1,workingSize:512,iterations:40};function Ve(e){let t=document.createElement("canvas"),r=t.getContext("2d"),o=typeof e=="string"&&e.startsWith("blob:");return new Promise((n,i)=>{if(!e||!r){i(new Error("Invalid file or canvas context"));return}let s=o&&fetch(e).then(u=>u.headers.get("Content-Type")),a=new Image;a.crossOrigin="anonymous";let c=performance.now();a.onload=async()=>{let u,p=await s;p?u=p==="image/svg+xml":typeof e=="string"?u=e.endsWith(".svg")||e.startsWith("data:image/svg+xml"):u=e.type==="image/svg+xml";let l=a.width||a.naturalWidth,_=a.height||a.naturalHeight;if(u){let S=l/_;l>_?(l=4096,_=4096/S):(_=4096,l=4096*S),a.width=l,a.height=_}let d=Math.min(l,_),v=oe.workingSize/d,f=Math.round(l*v),m=Math.round(_*v);oe.measurePerformance&&(console.log("[Processing Mode]"),console.log(`  Original: ${l}\xD7${_}`),console.log(`  Working: ${f}\xD7${m} (${(v*100).toFixed(1)}% scale)`),v<1&&console.log(`  Speedup: ~${Math.round(1/(v*v))}\xD7`)),t.width=l,t.height=_;let x=document.createElement("canvas");x.width=f,x.height=m;let P=x.getContext("2d");P.drawImage(a,0,0,f,m);let U=performance.now(),w=P.getImageData(0,0,f,m).data,C=new Uint8Array(f*m),N=new Uint8Array(f*m),B=0;for(let b=0,S=0;b<w.length;b+=4,S++){let k=w[b+3]===0?0:1;C[S]=k,B+=k}let j=[],A=[];for(let b=0;b<m;b++)for(let S=0;S<f;S++){let R=b*f+S;if(!C[R])continue;let k=!1;S===0||S===f-1||b===0||b===m-1?k=!0:k=!C[R-1]||!C[R+1]||!C[R-f]||!C[R+f]||!C[R-f-1]||!C[R-f+1]||!C[R+f-1]||!C[R+f+1],k?(N[R]=1,j.push(R)):A.push(R)}oe.measurePerformance&&(console.log(`[Mask Building] Time: ${(performance.now()-U).toFixed(2)}ms`),console.log(`  Shape pixels: ${B} / ${f*m} (${(B/(f*m)*100).toFixed(1)}%)`),console.log(`  Interior pixels: ${A.length}`),console.log(`  Boundary pixels: ${j.length}`));let D=qo(C,N,new Uint32Array(A),new Uint32Array(j),f,m),Ne=performance.now(),Z=Xo(D,C,N,f,m);oe.measurePerformance&&console.log(`[Poisson Solve] Time: ${(performance.now()-Ne).toFixed(2)}ms`);let ne=0,ye;for(let b=0;b<A.length;b++){let S=A[b];Z[S]>ne&&(ne=Z[S])}let Se=document.createElement("canvas");Se.width=f,Se.height=m;let Rt=Se.getContext("2d"),q=Rt.createImageData(f,m);for(let b=0;b<m;b++)for(let S=0;S<f;S++){let R=b*f+S,k=R*4;if(!C[R])q.data[k]=255,q.data[k+1]=255,q.data[k+2]=255,q.data[k+3]=0;else{let We=255*(1-Z[R]/ne);q.data[k]=We,q.data[k+1]=We,q.data[k+2]=We,q.data[k+3]=255}}Rt.putImageData(q,0,0),r.imageSmoothingEnabled=!0,r.imageSmoothingQuality="high",r.drawImage(Se,0,0,f,m,0,0,l,_);let z=r.getImageData(0,0,l,_),He=document.createElement("canvas");He.width=l,He.height=_;let Et=He.getContext("2d");Et.drawImage(a,0,0,l,_);let fo=Et.getImageData(0,0,l,_);for(let b=0;b<z.data.length;b+=4){let S=fo.data[b+3],R=z.data[b+3];S===0?(z.data[b]=255,z.data[b+1]=0):(z.data[b]=R===0?0:z.data[b],z.data[b+1]=S),z.data[b+2]=255,z.data[b+3]=255}r.putImageData(z,0,0),ye=z,t.toBlob(b=>{if(!b){i(new Error("Failed to create PNG blob"));return}if(oe.measurePerformance){let S=performance.now()-c;if(console.log(`[Total Processing Time] ${S.toFixed(2)}ms`),v<1){let R=S*Math.pow(l*_/(f*m),1.5);console.log(`[Estimated time at full resolution] ~${R.toFixed(0)}ms`),console.log(`[Time saved] ~${(R-S).toFixed(0)}ms (${Math.round(R/S)}\xD7 faster)`)}}n({imageData:ye,pngBlob:b})},"image/png")},a.onerror=()=>i(new Error("Failed to load image")),a.src=typeof e=="string"?e:URL.createObjectURL(e)})}function qo(e,t,r,o,n,i){let s=r.length,a=new Int32Array(s*4);for(let c=0;c<s;c++){let u=r[c],p=u%n,l=Math.floor(u/n);a[c*4+0]=p<n-1&&e[u+1]?u+1:-1,a[c*4+1]=p>0&&e[u-1]?u-1:-1,a[c*4+2]=l>0&&e[u-n]?u-n:-1,a[c*4+3]=l<i-1&&e[u+n]?u+n:-1}return{interiorPixels:r,boundaryPixels:o,pixelCount:s,neighborIndices:a}}function Xo(e,t,r,o,n){let i=oe.iterations,s=.01,a=new Float32Array(o*n),{interiorPixels:c,neighborIndices:u,pixelCount:p}=e,l=performance.now(),_=1.9,d=[],g=[];for(let v=0;v<p;v++){let f=c[v],m=f%o,x=Math.floor(f/o);(m+x)%2===0?d.push(v):g.push(v)}for(let v=0;v<i;v++){for(let f of d){let m=c[f],x=u[f*4+0],P=u[f*4+1],U=u[f*4+2],T=u[f*4+3],w=0;x>=0&&(w+=a[x]),P>=0&&(w+=a[P]),U>=0&&(w+=a[U]),T>=0&&(w+=a[T]);let C=(s+w)/4;a[m]=_*C+(1-_)*a[m]}for(let f of g){let m=c[f],x=u[f*4+0],P=u[f*4+1],U=u[f*4+2],T=u[f*4+3],w=0;x>=0&&(w+=a[x]),P>=0&&(w+=a[P]),U>=0&&(w+=a[U]),T>=0&&(w+=a[T]);let C=(s+w)/4;a[m]=_*C+(1-_)*a[m]}}if(oe.measurePerformance){let v=performance.now()-l;console.log(`[Optimized Poisson Solver (SOR \u03C9=${_})]`),console.log(`  Working size: ${o}\xD7${n}`),console.log(`  Iterations: ${i}`),console.log(`  Time: ${v.toFixed(2)}ms`),console.log(`  Interior pixels processed: ${p}`),console.log(`  Speed: ${(i*p/(v*1e3)).toFixed(2)} Mpixels/sec`)}return a}var _t={none:0,circle:1,daisy:2,diamond:3,metaballs:4};function Oe(e){if(Array.isArray(e))return e.length===4?e:e.length===3?[...e,1]:fe;if(typeof e!="string")return fe;let t,r,o,n=1;if(e.startsWith("#"))[t,r,o,n]=Yo(e);else if(e.startsWith("rgb")){let i=Jo(e);if(i===null)return fe;[t,r,o,n]=i}else if(e.startsWith("hsl")){let i=Zo(e);if(i===null)return fe;[t,r,o,n]=Ko(i)}else return console.error("Unsupported color format",e),fe;return[De(t,0,1),De(r,0,1),De(o,0,1),De(n,0,1)]}function Yo(e){if(e=e.replace(/^#/,""),(e.length===3||e.length===4)&&(e=e.split("").map(i=>i+i).join("")),e.length===6&&(e=e+"ff"),!/^[0-9a-f]{8}$/i.test(e))return console.warn("Invalid hex color"),fe;let t=parseInt(e.slice(0,2),16)/255,r=parseInt(e.slice(2,4),16)/255,o=parseInt(e.slice(4,6),16)/255,n=parseInt(e.slice(6,8),16)/255;return[t,r,o,n]}function Jo(e){let t=e.match(/^rgba?\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([0-9.]+))?\s*\)$/i);return t?[parseInt(t[1]??"0")/255,parseInt(t[2]??"0")/255,parseInt(t[3]??"0")/255,t[4]===void 0?1:parseFloat(t[4])]:null}function Zo(e){let t=e.match(/^hsla?\s*\(\s*(\d+)\s*,\s*(\d+)%\s*,\s*(\d+)%\s*(?:,\s*([0-9.]+))?\s*\)$/i);return t?[parseInt(t[1]??"0"),parseInt(t[2]??"0"),parseInt(t[3]??"0"),t[4]===void 0?1:parseFloat(t[4])]:null}function Ko(e){let[t,r,o,n]=e,i=t/360,s=r/100,a=o/100,c,u,p;if(r===0)c=u=p=a;else{let l=(g,v,f)=>(f<0&&(f+=1),f>1&&(f-=1),f<.16666666666666666?g+(v-g)*6*f:f<.5?v:f<.6666666666666666?g+(v-g)*(.6666666666666666-f)*6:g),_=a<.5?a*(1+s):a+s-a*s,d=2*a-_;c=l(d,_,i+1/3),u=l(d,_,i),p=l(d,_,i-1/3)}return[c,u,p,n]}var De=(e,t,r)=>Math.min(Math.max(e,t),r),fe=[.5,.5,.5,1];var mt="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==";re();function Or(e){let t=G(void 0),r=Q(o=>{let n=e.map(i=>{if(i!=null){if(typeof i=="function"){let s=i,a=s(o);return typeof a=="function"?a:()=>{s(null)}}return i.current=o,()=>{i.current=null}}});return()=>{n.forEach(i=>i?.())}},e);return $(()=>e.every(o=>o==null)?null:o=>{t.current&&(t.current(),t.current=void 0),o!=null&&(t.current=r(o))},e)}function dt(e){if(e.naturalWidth<1024&&e.naturalHeight<1024){if(e.naturalWidth<1||e.naturalHeight<1)return;let t=e.naturalWidth/e.naturalHeight;e.width=Math.round(t>1?1024*t:1024),e.height=Math.round(t>1?1024:1024/t)}}var Gr=Ut(gt(),1);async function Wr(e){let t={},r=[],o=i=>{try{return i.startsWith("/")||new URL(i),!0}catch{return!1}},n=i=>{try{return i.startsWith("/")?!1:new URL(i,window.location.origin).origin!==window.location.origin}catch{return!1}};return Object.entries(e).forEach(([i,s])=>{if(typeof s=="string"){let a=s||mt;if(!o(a)){console.warn(`Uniform "${i}" has invalid URL "${a}". Skipping image loading.`);return}let c=new Promise((u,p)=>{let l=new Image;n(a)&&(l.crossOrigin="anonymous"),l.onload=()=>{dt(l),t[i]=l,u()},l.onerror=()=>{console.error(`Could not set uniforms. Failed to load image at ${a}`),p()},l.src=a});r.push(c)}else if(s instanceof HTMLImageElement){let a=s.decode().then(()=>{dt(s),t[i]=s});r.push(a)}else t[i]=s}),await Promise.all(r),t}var vt=ke(function({fragmentShader:t,uniforms:r,webGlContextAttributes:o,speed:n=0,frame:i=0,width:s,height:a,minPixelRatio:c,maxPixelCount:u,mipmaps:p,style:l,..._},d){let[g,v]=O(!1),f=G(null),m=G(null),x=G(o);L(()=>((async()=>{let T=await Wr(r);f.current&&!m.current&&(m.current=new xe(f.current,t,T,x.current,n,i,c,u,p),v(!0))})(),()=>{m.current?.dispose(),m.current=null}),[t]),L(()=>{let U=!1;return(async()=>{let w=await Wr(r);U||m.current?.setUniforms(w)})(),()=>{U=!0}},[r,g]),L(()=>{m.current?.setSpeed(n)},[n,g]),L(()=>{m.current?.setMaxPixelCount(u)},[u,g]),L(()=>{m.current?.setMinPixelRatio(c)},[c,g]),L(()=>{m.current?.setFrame(i)},[i,g]);let P=Or([f,d]);return(0,Gr.jsx)("div",{ref:P,style:s!==void 0||a!==void 0?{width:typeof s=="string"&&isNaN(+s)===!1?+s:s,height:typeof a=="string"&&isNaN(+a)===!1?+a:a,...l}:l,..._})});vt.displayName="ShaderMount";var xt="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==";var an=e=>typeof e=="object"&&typeof e.then=="function",$r=[];function ln(e,t){if(e===t)return!0;if(!e||!t)return!1;let r=e.length;if(t.length!==r)return!1;for(let o=0;o<r;o++)if(e[o]!==t[o])return!1;return!0}function un(e,t=null){t===null&&(t=[e]);for(let o of $r)if(ln(t,o.keys)){if(Object.prototype.hasOwnProperty.call(o,"error"))throw o.error;if(Object.prototype.hasOwnProperty.call(o,"response"))return o.response;throw o.promise}let r={keys:t,promise:(an(e)?e:e(...t)).then(o=>{r.response=o}).catch(o=>r.error=o)};throw $r.push(r),r.promise}var jr=(e,t)=>un(e,t);re();var qr=Ut(gt(),1),M={name:"Default",params:{...ce,scale:.6,speed:1,frame:0,colorBack:"#AAAAAC",colorTint:"#ffffff",distortion:.07,repetition:2,shiftRed:.3,shiftBlue:.3,contour:.4,softness:.1,angle:70,shape:"diamond"}},ti={name:"Noir",params:{...ce,scale:.6,speed:1,frame:0,colorBack:"#000000",colorTint:"#606060",softness:.45,repetition:1.5,shiftRed:0,shiftBlue:0,distortion:0,contour:0,angle:90,shape:"diamond"}},ri={name:"Backdrop",params:{...ce,speed:1,frame:0,scale:1,colorBack:"#AAAAAC",colorTint:"#ffffff",softness:.05,repetition:1.5,shiftRed:.3,shiftBlue:.3,distortion:.1,contour:.4,shape:"none",angle:90,worldWidth:0,worldHeight:0}},oi={name:"Stripes",params:{...ce,speed:1,frame:0,scale:.6,colorBack:"#000000",colorTint:"#2c5d72",softness:.8,repetition:6,shiftRed:1,shiftBlue:-1,distortion:.4,contour:.4,shape:"circle",angle:0}};var bt=Ie(function({colorBack:t=M.params.colorBack,colorTint:r=M.params.colorTint,speed:o=M.params.speed,frame:n=M.params.frame,image:i="",contour:s=M.params.contour,distortion:a=M.params.distortion,softness:c=M.params.softness,repetition:u=M.params.repetition,shiftRed:p=M.params.shiftRed,shiftBlue:l=M.params.shiftBlue,angle:_=M.params.angle,shape:d=M.params.shape,suspendWhenProcessingImage:g=!1,fit:v=M.params.fit,scale:f=M.params.scale,rotation:m=M.params.rotation,originX:x=M.params.originX,originY:P=M.params.originY,offsetX:U=M.params.offsetX,offsetY:T=M.params.offsetY,worldWidth:w=M.params.worldWidth,worldHeight:C=M.params.worldHeight,...N}){let B=typeof i=="string"?i:i.src,[j,A]=O(xt),D;g&&typeof window<"u"&&B?D=jr(()=>Ve(B).then(Z=>URL.createObjectURL(Z.pngBlob)),[B,"liquid-metal"]):D=j,J(()=>{if(g)return;if(!B){A(xt);return}let Z,ne=!0;return Ve(B).then(ye=>{ne&&(Z=URL.createObjectURL(ye.pngBlob),A(Z))}),()=>{ne=!1}},[B,g]);let Ne={u_colorBack:Oe(t),u_colorTint:Oe(r),u_image:D,u_contour:s,u_distortion:a,u_softness:c,u_repetition:u,u_shiftRed:p,u_shiftBlue:l,u_angle:_,u_isImage:!!i,u_shape:_t[d],u_fit:ft[v],u_scale:f,u_rotation:m,u_offsetX:U,u_offsetY:T,u_originX:x,u_originY:P,u_worldWidth:w,u_worldHeight:C};return(0,qr.jsx)(vt,{...N,speed:o,frame:n,fragmentShader:pt,mipmaps:["u_image"],uniforms:Ne})});re();X();Be();X();var Yr=0,Jr=1;function Zr(e,t){Yr=e,Jr=t}var Kr=()=>Yr,Qr=()=>({width:1920,height:1080,fps:30,durationInFrames:Jr});var Xr=(e,t,r)=>3*(1-e)**2*e*t+3*(1-e)*e**2*r+e**3,ze={linear:e=>e,quad:e=>e**2,poly:e=>t=>t**e,back:(e=1.70158)=>t=>t*t*((e+1)*t-e),circle:e=>1-Math.sqrt(1-e*e),cubic:e=>e**3,sin:e=>1-Math.cos(e*Math.PI/2),exp:e=>e===0?0:2**(10*(e-1)),in:e=>e,out:e=>t=>1-e(1-t),inOut:e=>t=>t<.5?e(t*2)/2:1-e(2-t*2)/2,bezier:(e,t,r,o)=>n=>{let i=0,s=1;if(n<=0||n>=1)return n;for(let a=0;a<18;a+=1){let c=(i+s)/2;Xr(c,e,r)<n?i=c:s=c}return Xr((i+s)/2,t,o)}};var cn=se(null),eo=1920,to=1080,ro=(e,t)=>{eo=e,to=t},oo=()=>le(cn)??Kr(),yt=()=>({...Qr(),width:eo,height:to}),_i={...ze,ease:ze.bezier(.42,0,1,1),bezierFn:ze.bezier};var no=()=>0,io=e=>{};re();var St=30;function so(){let{fps:e}=yt();return oo()*St/e}function ao(){let e=yt();return $(()=>({...e,fps:St,durationInFrames:e.durationInFrames*St/e.fps}),[e])}Le();function lo({speed:e=1,colorBack:t="#2a2a30",colorTint:r="#8a8a95",distortion:o=.1,repetition:n=1.5,contour:i=.4,softness:s=.05,shape:a="none",className:c,...u}){let p=so(),{fps:l,width:_,height:d}=ao(),[g]=O(()=>no("shader-liquid-metal")),v=Q(f=>{f&&requestAnimationFrame(()=>requestAnimationFrame(()=>io(g)))},[g]);return be("div",{ref:v,className:c,style:{position:"absolute",inset:0},children:be(bt,{speed:0,frame:p/l*e*1e3,colorBack:t,colorTint:r,distortion:o,repetition:n,contour:i,softness:s,shape:a,fit:"cover",width:_,height:d,...u})})}X();var fn;function uo(e){fn=typeof e=="string"?e:void 0}function wt(e,t){if(Array.isArray(t)){if(!Array.isArray(e)||e.length!==t.length)throw Error("\u8BF7\u4FDD\u7559\u793A\u4F8B\u7684\u9879\u76EE\u6570\u91CF");return t.map((r,o)=>wt(e[o],r))}if(t&&typeof t=="object"){if(!e||typeof e!="object"||Array.isArray(e))throw Error("\u8BF7\u8F93\u5165 JSON \u5BF9\u8C61");let r=e,o=t;if(Object.keys(r).some(n=>!Object.hasOwn(o,n)))throw Error("\u5B58\u5728\u672A\u77E5\u53C2\u6570");return Object.fromEntries(Object.entries(o).map(([n,i])=>[n,Object.hasOwn(r,n)?wt(r[n],i):i]))}if(typeof e!=typeof t)throw Error("\u53C2\u6570\u7C7B\u578B\u4E0E\u793A\u4F8B\u4E0D\u540C");if(typeof e=="number"&&(!Number.isFinite(e)||Math.abs(e)>1e9))throw Error("\u6570\u503C\u8D85\u51FA\u652F\u6301\u8303\u56F4");if(typeof e=="string"&&(e.length>240||/\b(?:url\s*\(|https?:|data:|file:)/i.test(e)))throw Error("\u8BF7\u8F93\u5165\u4E0D\u542B\u5916\u90E8\u7D20\u6750\u94FE\u63A5\u7684\u77ED\u6587\u5B57");if(typeof t=="string"&&/^#[a-f0-9]{6}$/i.test(t)&&(typeof e!="string"||!/^#[a-f0-9]{6}$/i.test(e)))throw Error("\u989C\u8272\u8BF7\u7528\u516D\u4F4D\u5341\u516D\u8FDB\u5236");return e}function co(e){let t=document.querySelector("#remocn-host"),r=document.querySelector("#root"),o=t.parentElement.getBoundingClientRect(),n=t.dataset.shader==="true",i=n?Math.round(o.width):Number(t.dataset.width),s=n?Math.round(o.height):Number(t.dataset.height),a=Number(t.dataset.frames),c=Number(r.dataset.duration),u=window.__OC_VARS??{};t.style.width=i+"px",t.style.height=s+"px",t.style.transform="translate(-50%,-50%) scale("+Math.min(o.width/i,o.height/s)+")";let p=window.gsap.timeline({paused:!0});window.__timelines={root:p},u.bg==="transparent"&&r.classList.add("bg-transparent");try{let l=JSON.parse(document.querySelector("#remocn-default").textContent),_=wt(typeof u.props=="string"?JSON.parse(u.props):u.props??{},l);if(n){if(!document.createElement("canvas").getContext("webgl2"))throw Error("\u6B64\u7248\u5F0F\u9700\u8981 WebGL 2");window.ODSeek=()=>new Promise(v=>requestAnimationFrame(()=>requestAnimationFrame(()=>v())))}uo(_.shotCaption),ro(i,s);let d={value:0},g=()=>{Zr(Math.min(a-1,Math.round(d.value)),a),K(F(e,_),t)};g(),p.to(d,{value:a-1,duration:c,ease:"none",onUpdate:g})}catch(l){t.dataset.error=l.message,t.textContent="\u52A8\u6548\u6570\u636E\u6709\u8BEF\u3002"+t.dataset.error,p.set({},{},c)}}co(lo);})();
