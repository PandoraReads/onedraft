(()=>{var jr=Object.create;var ce=Object.defineProperty;var $r=Object.getOwnPropertyDescriptor;var qr=Object.getOwnPropertyNames;var Xr=Object.getPrototypeOf,Yr=Object.prototype.hasOwnProperty;var fe=(e,t)=>()=>(e&&(t=e(e=0)),t);var Jr=(e,t)=>()=>(t||e((t={exports:{}}).exports,t),t.exports),st=(e,t)=>{for(var r in t)ce(e,r,{get:t[r],enumerable:!0})},lt=(e,t,r,o)=>{if(t&&typeof t=="object"||typeof t=="function")for(let n of qr(t))!Yr.call(e,n)&&n!==r&&ce(e,n,{get:()=>t[n],enumerable:!(o=$r(t,n))||o.enumerable});return e};var ut=(e,t,r)=>(r=e!=null?jr(Xr(e)):{},lt(t||!e||!e.__esModule?ce(r,"default",{value:e,enumerable:!0}):r,e)),ct=e=>lt(ce({},"__esModule",{value:!0}),e);function U(e,t){for(var r in t)e[r]=t[r];return e}function Be(e){e&&e.parentNode&&e.parentNode.removeChild(e)}function R(e,t,r){var o,n,i,a={};for(i in t)i=="key"?o=t[i]:i=="ref"?n=t[i]:a[i]=t[i];if(arguments.length>2&&(a.children=arguments.length>3?re.call(arguments,2):r),typeof e=="function"&&e.defaultProps!=null)for(i in e.defaultProps)a[i]===void 0&&(a[i]=e.defaultProps[i]);return ee(e,a,o,n,null)}function ee(e,t,r,o,n){var i={type:e,props:t,key:r,ref:o,__k:null,__:null,__b:0,__e:null,__c:null,constructor:void 0,__v:n??++mt,__i:-1,__u:0};return n==null&&m.vnode!=null&&m.vnode(i),i}function me(){return{current:null}}function w(e){return e.children}function E(e,t){this.props=e,this.context=t}function $(e,t){if(t==null)return e.__?$(e.__,e.__i+1):null;for(var r;t<e.__k.length;t++)if((r=e.__k[t])!=null&&r.__e!=null)return r.__e;return typeof e.type=="function"?$(e):null}function yt(e){var t,r;if((e=e.__)!=null&&e.__c!=null){for(e.__e=e.__c.base=null,t=0;t<e.__k.length;t++)if((r=e.__k[t])!=null&&r.__e!=null){e.__e=e.__c.base=r.__e;break}return yt(e)}}function Ue(e){(!e.__d&&(e.__d=!0)&&L.push(e)&&!pe.__r++||ft!=m.debounceRendering)&&((ft=m.debounceRendering)||ht)(pe)}function pe(){for(var e,t,r,o,n,i,a,s=1;L.length;)L.length>s&&L.sort(dt),e=L.shift(),s=L.length,e.__d&&(r=void 0,o=void 0,n=(o=(t=e).__v).__e,i=[],a=[],t.__P&&((r=U({},o)).__v=o.__v+1,m.vnode&&m.vnode(r),ke(t.__P,r,o,t.__n,t.__P.namespaceURI,32&o.__u?[n]:null,i,n??$(o),!!(32&o.__u),a),r.__v=o.__v,r.__.__k[r.__i]=r,Rt(i,r,a),o.__e=o.__=null,r.__e!=n&&yt(r)));pe.__r=0}function bt(e,t,r,o,n,i,a,s,c,u,f){var l,p,_,d,b,v,h,g=o&&o.__k||xt,P=t.length;for(c=Qr(r,t,g,c,P),l=0;l<P;l++)(_=r.__k[l])!=null&&(p=_.__i==-1?te:g[_.__i]||te,_.__i=l,v=ke(e,_,p,n,i,a,s,c,u,f),d=_.__e,_.ref&&p.ref!=_.ref&&(p.ref&&Ne(p.ref,null,_),f.push(_.ref,_.__c||d,_)),b==null&&d!=null&&(b=d),(h=!!(4&_.__u))||p.__k===_.__k?c=St(_,c,e,h):typeof _.type=="function"&&v!==void 0?c=v:d&&(c=d.nextSibling),_.__u&=-7);return r.__e=b,c}function Qr(e,t,r,o,n){var i,a,s,c,u,f=r.length,l=f,p=0;for(e.__k=new Array(n),i=0;i<n;i++)(a=t[i])!=null&&typeof a!="boolean"&&typeof a!="function"?(typeof a=="string"||typeof a=="number"||typeof a=="bigint"||a.constructor==String?a=e.__k[i]=ee(null,a,null,null,null):oe(a)?a=e.__k[i]=ee(w,{children:a},null,null,null):a.constructor===void 0&&a.__b>0?a=e.__k[i]=ee(a.type,a.props,a.key,a.ref?a.ref:null,a.__v):e.__k[i]=a,c=i+p,a.__=e,a.__b=e.__b+1,s=null,(u=a.__i=eo(a,r,c,l))!=-1&&(l--,(s=r[u])&&(s.__u|=2)),s==null||s.__v==null?(u==-1&&(n>f?p--:n<f&&p++),typeof a.type!="function"&&(a.__u|=4)):u!=c&&(u==c-1?p--:u==c+1?p++:(u>c?p--:p++,a.__u|=4))):e.__k[i]=null;if(l)for(i=0;i<f;i++)(s=r[i])!=null&&(2&s.__u)==0&&(s.__e==o&&(o=$(s)),Ct(s,s));return o}function St(e,t,r,o){var n,i;if(typeof e.type=="function"){for(n=e.__k,i=0;n&&i<n.length;i++)n[i]&&(n[i].__=e,t=St(n[i],t,r,o));return t}e.__e!=t&&(o&&(t&&e.type&&!t.parentNode&&(t=$(e)),r.insertBefore(e.__e,t||null)),t=e.__e);do t=t&&t.nextSibling;while(t!=null&&t.nodeType==8);return t}function A(e,t){return t=t||[],e==null||typeof e=="boolean"||(oe(e)?e.some(function(r){A(r,t)}):t.push(e)),t}function eo(e,t,r,o){var n,i,a,s=e.key,c=e.type,u=t[r],f=u!=null&&(2&u.__u)==0;if(u===null&&s==null||f&&s==u.key&&c==u.type)return r;if(o>(f?1:0)){for(n=r-1,i=r+1;n>=0||i<t.length;)if((u=t[a=n>=0?n--:i++])!=null&&(2&u.__u)==0&&s==u.key&&c==u.type)return a}return-1}function _t(e,t,r){t[0]=="-"?e.setProperty(t,r??""):e[t]=r==null?"":typeof r!="number"||Kr.test(t)?r:r+"px"}function _e(e,t,r,o,n){var i,a;e:if(t=="style")if(typeof r=="string")e.style.cssText=r;else{if(typeof o=="string"&&(e.style.cssText=o=""),o)for(t in o)r&&t in r||_t(e.style,t,"");if(r)for(t in r)o&&r[t]==o[t]||_t(e.style,t,r[t])}else if(t[0]=="o"&&t[1]=="n")i=t!=(t=t.replace(vt,"$1")),a=t.toLowerCase(),t=a in e||t=="onFocusOut"||t=="onFocusIn"?a.slice(2):t.slice(2),e.l||(e.l={}),e.l[t+i]=r,r?o?r.u=o.u:(r.u=Te,e.addEventListener(t,i?Fe:Me,i)):e.removeEventListener(t,i?Fe:Me,i);else{if(n=="http://www.w3.org/2000/svg")t=t.replace(/xlink(H|:h)/,"h").replace(/sName$/,"s");else if(t!="width"&&t!="height"&&t!="href"&&t!="list"&&t!="form"&&t!="tabIndex"&&t!="download"&&t!="rowSpan"&&t!="colSpan"&&t!="role"&&t!="popover"&&t in e)try{e[t]=r??"";break e}catch{}typeof r=="function"||(r==null||r===!1&&t[4]!="-"?e.removeAttribute(t):e.setAttribute(t,t=="popover"&&r==1?"":r))}}function pt(e){return function(t){if(this.l){var r=this.l[t.type+e];if(t.t==null)t.t=Te++;else if(t.t<r.u)return;return r(m.event?m.event(t):t)}}}function ke(e,t,r,o,n,i,a,s,c,u){var f,l,p,_,d,b,v,h,g,P,C,I,V,at,ue,Q,Pe,F=t.type;if(t.constructor!==void 0)return null;128&r.__u&&(c=!!(32&r.__u),i=[s=t.__e=r.__e]),(f=m.__b)&&f(t);e:if(typeof F=="function")try{if(h=t.props,g="prototype"in F&&F.prototype.render,P=(f=F.contextType)&&o[f.__c],C=f?P?P.props.value:f.__:o,r.__c?v=(l=t.__c=r.__c).__=l.__E:(g?t.__c=l=new F(h,C):(t.__c=l=new E(h,C),l.constructor=F,l.render=ro),P&&P.sub(l),l.state||(l.state={}),l.__n=o,p=l.__d=!0,l.__h=[],l._sb=[]),g&&l.__s==null&&(l.__s=l.state),g&&F.getDerivedStateFromProps!=null&&(l.__s==l.state&&(l.__s=U({},l.__s)),U(l.__s,F.getDerivedStateFromProps(h,l.__s))),_=l.props,d=l.state,l.__v=t,p)g&&F.getDerivedStateFromProps==null&&l.componentWillMount!=null&&l.componentWillMount(),g&&l.componentDidMount!=null&&l.__h.push(l.componentDidMount);else{if(g&&F.getDerivedStateFromProps==null&&h!==_&&l.componentWillReceiveProps!=null&&l.componentWillReceiveProps(h,C),t.__v==r.__v||!l.__e&&l.shouldComponentUpdate!=null&&l.shouldComponentUpdate(h,l.__s,C)===!1){for(t.__v!=r.__v&&(l.props=h,l.state=l.__s,l.__d=!1),t.__e=r.__e,t.__k=r.__k,t.__k.some(function(j){j&&(j.__=t)}),I=0;I<l._sb.length;I++)l.__h.push(l._sb[I]);l._sb=[],l.__h.length&&a.push(l);break e}l.componentWillUpdate!=null&&l.componentWillUpdate(h,l.__s,C),g&&l.componentDidUpdate!=null&&l.__h.push(function(){l.componentDidUpdate(_,d,b)})}if(l.context=C,l.props=h,l.__P=e,l.__e=!1,V=m.__r,at=0,g){for(l.state=l.__s,l.__d=!1,V&&V(t),f=l.render(l.props,l.state,l.context),ue=0;ue<l._sb.length;ue++)l.__h.push(l._sb[ue]);l._sb=[]}else do l.__d=!1,V&&V(t),f=l.render(l.props,l.state,l.context),l.state=l.__s;while(l.__d&&++at<25);l.state=l.__s,l.getChildContext!=null&&(o=U(U({},o),l.getChildContext())),g&&!p&&l.getSnapshotBeforeUpdate!=null&&(b=l.getSnapshotBeforeUpdate(_,d)),Q=f,f!=null&&f.type===w&&f.key==null&&(Q=wt(f.props.children)),s=bt(e,oe(Q)?Q:[Q],t,r,o,n,i,a,s,c,u),l.base=t.__e,t.__u&=-161,l.__h.length&&a.push(l),v&&(l.__E=l.__=null)}catch(j){if(t.__v=null,c||i!=null)if(j.then){for(t.__u|=c?160:128;s&&s.nodeType==8&&s.nextSibling;)s=s.nextSibling;i[i.indexOf(s)]=null,t.__e=s}else{for(Pe=i.length;Pe--;)Be(i[Pe]);Ae(t)}else t.__e=r.__e,t.__k=r.__k,j.then||Ae(t);m.__e(j,t,r)}else i==null&&t.__v==r.__v?(t.__k=r.__k,t.__e=r.__e):s=t.__e=to(r.__e,t,r,o,n,i,a,c,u);return(f=m.diffed)&&f(t),128&t.__u?void 0:s}function Ae(e){e&&e.__c&&(e.__c.__e=!0),e&&e.__k&&e.__k.forEach(Ae)}function Rt(e,t,r){for(var o=0;o<r.length;o++)Ne(r[o],r[++o],r[++o]);m.__c&&m.__c(t,e),e.some(function(n){try{e=n.__h,n.__h=[],e.some(function(i){i.call(n)})}catch(i){m.__e(i,n.__v)}})}function wt(e){return typeof e!="object"||e==null||e.__b&&e.__b>0?e:oe(e)?e.map(wt):U({},e)}function to(e,t,r,o,n,i,a,s,c){var u,f,l,p,_,d,b,v=r.props||te,h=t.props,g=t.type;if(g=="svg"?n="http://www.w3.org/2000/svg":g=="math"?n="http://www.w3.org/1998/Math/MathML":n||(n="http://www.w3.org/1999/xhtml"),i!=null){for(u=0;u<i.length;u++)if((_=i[u])&&"setAttribute"in _==!!g&&(g?_.localName==g:_.nodeType==3)){e=_,i[u]=null;break}}if(e==null){if(g==null)return document.createTextNode(h);e=document.createElementNS(n,g,h.is&&h),s&&(m.__m&&m.__m(t,i),s=!1),i=null}if(g==null)v===h||s&&e.data==h||(e.data=h);else{if(i=i&&re.call(e.childNodes),!s&&i!=null)for(v={},u=0;u<e.attributes.length;u++)v[(_=e.attributes[u]).name]=_.value;for(u in v)if(_=v[u],u!="children"){if(u=="dangerouslySetInnerHTML")l=_;else if(!(u in h)){if(u=="value"&&"defaultValue"in h||u=="checked"&&"defaultChecked"in h)continue;_e(e,u,null,_,n)}}for(u in h)_=h[u],u=="children"?p=_:u=="dangerouslySetInnerHTML"?f=_:u=="value"?d=_:u=="checked"?b=_:s&&typeof _!="function"||v[u]===_||_e(e,u,_,v[u],n);if(f)s||l&&(f.__html==l.__html||f.__html==e.innerHTML)||(e.innerHTML=f.__html),t.__k=[];else if(l&&(e.innerHTML=""),bt(t.type=="template"?e.content:e,oe(p)?p:[p],t,r,o,g=="foreignObject"?"http://www.w3.org/1999/xhtml":n,i,a,i?i[0]:r.__k&&$(r,0),s,c),i!=null)for(u=i.length;u--;)Be(i[u]);s||(u="value",g=="progress"&&d==null?e.removeAttribute("value"):d!=null&&(d!==e[u]||g=="progress"&&!d||g=="option"&&d!=v[u])&&_e(e,u,d,v[u],n),u="checked",b!=null&&b!=e[u]&&_e(e,u,b,v[u],n))}return e}function Ne(e,t,r){try{if(typeof e=="function"){var o=typeof e.__u=="function";o&&e.__u(),o&&t==null||(e.__u=e(t))}else e.current=t}catch(n){m.__e(n,r)}}function Ct(e,t,r){var o,n;if(m.unmount&&m.unmount(e),(o=e.ref)&&(o.current&&o.current!=e.__e||Ne(o,null,t)),(o=e.__c)!=null){if(o.componentWillUnmount)try{o.componentWillUnmount()}catch(i){m.__e(i,t)}o.base=o.__P=null}if(o=e.__k)for(n=0;n<o.length;n++)o[n]&&Ct(o[n],t,r||typeof e.type!="function");r||Be(e.__e),e.__c=e.__=e.__e=void 0}function ro(e,t,r){return this.constructor(e,r)}function O(e,t,r){var o,n,i,a;t==document&&(t=document.documentElement),m.__&&m.__(e,t),n=(o=typeof r=="function")?null:r&&r.__k||t.__k,i=[],a=[],ke(t,e=(!o&&r||t).__k=R(w,null,[e]),n||te,te,t.namespaceURI,!o&&r?[r]:n?null:t.firstChild?re.call(t.childNodes):null,i,!o&&r?r:n?n.__e:t.firstChild,o,a),Rt(i,e,a)}function ze(e,t){O(e,t,ze)}function Et(e,t,r){var o,n,i,a,s=U({},e.props);for(i in e.type&&e.type.defaultProps&&(a=e.type.defaultProps),t)i=="key"?o=t[i]:i=="ref"?n=t[i]:s[i]=t[i]===void 0&&a!=null?a[i]:t[i];return arguments.length>2&&(s.children=arguments.length>3?re.call(arguments,2):r),ee(e.type,s,o||e.key,n||e.ref,null)}function q(e){function t(r){var o,n;return this.getChildContext||(o=new Set,(n={})[t.__c]=this,this.getChildContext=function(){return n},this.componentWillUnmount=function(){o=null},this.shouldComponentUpdate=function(i){this.props.value!=i.value&&o.forEach(function(a){a.__e=!0,Ue(a)})},this.sub=function(i){o.add(i);var a=i.componentWillUnmount;i.componentWillUnmount=function(){o&&o.delete(i),a&&a.call(i)}}),r.children}return t.__c="__cC"+gt++,t.__=e,t.Provider=t.__l=(t.Consumer=function(r,o){return r.children(o)}).contextType=t,t}var re,m,mt,Zr,L,ft,ht,dt,vt,Te,Me,Fe,gt,te,xt,Kr,oe,N=fe(()=>{te={},xt=[],Kr=/acit|ex(?:s|g|n|p|$)|rph|grid|ows|mnc|ntw|ine[ch]|zoo|^ord|itera/i,oe=Array.isArray;re=xt.slice,m={__e:function(e,t,r,o){for(var n,i,a;t=t.__;)if((n=t.__c)&&!n.__)try{if((i=n.constructor)&&i.getDerivedStateFromError!=null&&(n.setState(i.getDerivedStateFromError(e)),a=n.__d),n.componentDidCatch!=null&&(n.componentDidCatch(e,o||{}),a=n.__d),a)return n.__E=n}catch(s){e=s}throw e}},mt=0,Zr=function(e){return e!=null&&e.constructor===void 0},E.prototype.setState=function(e,t){var r;r=this.__s!=null&&this.__s!=this.state?this.__s:this.__s=U({},this.state),typeof e=="function"&&(e=e(U({},r),this.props)),e&&U(r,e),e!=null&&this.__v&&(t&&this._sb.push(t),Ue(this))},E.prototype.forceUpdate=function(e){this.__v&&(this.__e=!0,e&&this.__h.push(e),Ue(this))},E.prototype.render=w,L=[],ht=typeof Promise=="function"?Promise.prototype.then.bind(Promise.resolve()):setTimeout,dt=function(e,t){return e.__v.__b-t.__v.__b},pe.__r=0,vt=/(PointerCapture)$|Capture$/i,Te=0,Me=pt(!1),Fe=pt(!0),gt=0});function H(e,t){y.__h&&y.__h(x,e,X||t),X=0;var r=x.__H||(x.__H={__:[],__h:[]});return e>=r.__.length&&r.__.push({}),r.__[e]}function T(e){return X=1,ne(zt,e)}function ne(e,t,r){var o=H(z++,2);if(o.t=e,!o.__c&&(o.__=[r?r(t):zt(void 0,t),function(s){var c=o.__N?o.__N[0]:o.__[0],u=o.t(c,s);c!==u&&(o.__N=[u,o.__[1]],o.__c.setState({}))}],o.__c=x,!x.__f)){var n=function(s,c,u){if(!o.__c.__H)return!0;var f=o.__c.__H.__.filter(function(p){return!!p.__c});if(f.every(function(p){return!p.__N}))return!i||i.call(this,s,c,u);var l=o.__c.props!==s;return f.forEach(function(p){if(p.__N){var _=p.__[0];p.__=p.__N,p.__N=void 0,_!==p.__[0]&&(l=!0)}}),i&&i.call(this,s,c,u)||l};x.__f=!0;var i=x.shouldComponentUpdate,a=x.componentWillUpdate;x.componentWillUpdate=function(s,c,u){if(this.__e){var f=i;i=void 0,n(s,c,u),i=f}a&&a.call(this,s,c,u)},x.shouldComponentUpdate=n}return o.__N||o.__}function M(e,t){var r=H(z++,3);!y.__s&&Ie(r.__H,t)&&(r.__=e,r.u=t,x.__H.__h.push(r))}function W(e,t){var r=H(z++,4);!y.__s&&Ie(r.__H,t)&&(r.__=e,r.u=t,x.__h.push(r))}function B(e){return X=5,k(function(){return{current:e}},[])}function de(e,t,r){X=6,W(function(){if(typeof e=="function"){var o=e(t());return function(){e(null),o&&typeof o=="function"&&o()}}if(e)return e.current=t(),function(){return e.current=null}},r==null?r:r.concat(e))}function k(e,t){var r=H(z++,7);return Ie(r.__H,t)&&(r.__=e(),r.__H=t,r.__h=e),r.__}function D(e,t){return X=8,k(function(){return e},t)}function Y(e){var t=x.context[e.__c],r=H(z++,9);return r.c=e,t?(r.__==null&&(r.__=!0,t.sub(x)),t.props.value):e.__}function ve(e,t){y.useDebugValue&&y.useDebugValue(t?t(e):e)}function oo(e){var t=H(z++,10),r=T();return t.__=e,x.componentDidCatch||(x.componentDidCatch=function(o,n){t.__&&t.__(o,n),r[1](o)}),[r[0],function(){r[1](void 0)}]}function ge(){var e=H(z++,11);if(!e.__){for(var t=x.__v;t!==null&&!t.__m&&t.__!==null;)t=t.__;var r=t.__m||(t.__m=[0,0]);e.__="P"+r[0]+"-"+r[1]++}return e.__}function no(){for(var e;e=Nt.shift();)if(e.__P&&e.__H)try{e.__H.__h.forEach(he),e.__H.__h.forEach(De),e.__H.__h=[]}catch(t){e.__H.__h=[],y.__e(t,e.__v)}}function io(e){var t,r=function(){clearTimeout(o),kt&&cancelAnimationFrame(t),setTimeout(e)},o=setTimeout(r,35);kt&&(t=requestAnimationFrame(r))}function he(e){var t=x,r=e.__c;typeof r=="function"&&(e.__c=void 0,r()),x=t}function De(e){var t=x;e.__c=e.__(),x=t}function Ie(e,t){return!e||e.length!==t.length||t.some(function(r,o){return r!==e[o]})}function zt(e,t){return typeof t=="function"?t(e):t}var z,x,Oe,Pt,X,Nt,y,Mt,Ft,Ut,At,Tt,Bt,kt,xe=fe(()=>{N();X=0,Nt=[],y=m,Mt=y.__b,Ft=y.__r,Ut=y.diffed,At=y.__c,Tt=y.unmount,Bt=y.__;y.__b=function(e){x=null,Mt&&Mt(e)},y.__=function(e,t){e&&t.__k&&t.__k.__m&&(e.__m=t.__k.__m),Bt&&Bt(e,t)},y.__r=function(e){Ft&&Ft(e),z=0;var t=(x=e.__c).__H;t&&(Oe===x?(t.__h=[],x.__h=[],t.__.forEach(function(r){r.__N&&(r.__=r.__N),r.u=r.__N=void 0})):(t.__h.forEach(he),t.__h.forEach(De),t.__h=[],z=0)),Oe=x},y.diffed=function(e){Ut&&Ut(e);var t=e.__c;t&&t.__H&&(t.__H.__h.length&&(Nt.push(t)!==1&&Pt===y.requestAnimationFrame||((Pt=y.requestAnimationFrame)||io)(no)),t.__H.__.forEach(function(r){r.u&&(r.__H=r.u),r.u=void 0})),Oe=x=null},y.__c=function(e,t){t.some(function(r){try{r.__h.forEach(he),r.__h=r.__h.filter(function(o){return!o.__||De(o)})}catch(o){t.some(function(n){n.__h&&(n.__h=[])}),t=[],y.__e(o,r.__v)}}),At&&At(e,t)},y.unmount=function(e){Tt&&Tt(e);var t,r=e.__c;r&&r.__H&&(r.__H.__.forEach(function(o){try{he(o)}catch(n){t=n}}),r.__H=void 0,t&&y.__e(t,r.__v))};kt=typeof requestAnimationFrame=="function"});var Xe={};st(Xe,{Children:()=>$t,Component:()=>E,Fragment:()=>w,PureComponent:()=>ye,StrictMode:()=>cr,Suspense:()=>ie,SuspenseList:()=>J,__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED:()=>tr,cloneElement:()=>ir,createContext:()=>q,createElement:()=>R,createFactory:()=>rr,createPortal:()=>Zt,createRef:()=>me,default:()=>bo,findDOMNode:()=>sr,flushSync:()=>ur,forwardRef:()=>Se,hydrate:()=>er,isElement:()=>fr,isFragment:()=>or,isMemo:()=>nr,isValidElement:()=>ae,lazy:()=>Jt,memo:()=>be,render:()=>Qt,startTransition:()=>We,unmountComponentAtNode:()=>ar,unstable_batchedUpdates:()=>lr,useCallback:()=>D,useContext:()=>Y,useDebugValue:()=>ve,useDeferredValue:()=>Ge,useEffect:()=>M,useErrorBoundary:()=>oo,useId:()=>ge,useImperativeHandle:()=>de,useInsertionEffect:()=>$e,useLayoutEffect:()=>W,useMemo:()=>k,useReducer:()=>ne,useRef:()=>B,useState:()=>T,useSyncExternalStore:()=>He,useTransition:()=>je,version:()=>yo});function jt(e,t){for(var r in t)e[r]=t[r];return e}function Le(e,t){for(var r in e)if(r!=="__source"&&!(r in t))return!0;for(var o in t)if(o!=="__source"&&e[o]!==t[o])return!0;return!1}function He(e,t){var r=t(),o=T({t:{__:r,u:t}}),n=o[0].t,i=o[1];return W(function(){n.__=r,n.u=t,Ve(n)&&i({t:n})},[e,r,t]),M(function(){return Ve(n)&&i({t:n}),e(function(){Ve(n)&&i({t:n})})},[e]),r}function Ve(e){var t,r,o=e.u,n=e.__;try{var i=o();return!((t=n)===(r=i)&&(t!==0||1/t==1/r)||t!=t&&r!=r)}catch{return!0}}function We(e){e()}function Ge(e){return e}function je(){return[!1,We]}function ye(e,t){this.props=e,this.context=t}function be(e,t){function r(n){var i=this.props.ref,a=i==n.ref;return!a&&i&&(i.call?i(null):i.current=null),t?!t(this.props,n)||!a:Le(this.props,n)}function o(n){return this.shouldComponentUpdate=r,R(e,n)}return o.displayName="Memo("+(e.displayName||e.name)+")",o.prototype.isReactComponent=!0,o.__f=!0,o.type=e,o}function Se(e){function t(r){var o=jt({},r);return delete o.ref,e(o,r.ref||null)}return t.$$typeof=ao,t.render=e,t.prototype.isReactComponent=t.__f=!0,t.displayName="ForwardRef("+(e.displayName||e.name)+")",t}function qt(e,t,r){return e&&(e.__c&&e.__c.__H&&(e.__c.__H.__.forEach(function(o){typeof o.__c=="function"&&o.__c()}),e.__c.__H=null),(e=jt({},e)).__c!=null&&(e.__c.__P===r&&(e.__c.__P=t),e.__c.__e=!0,e.__c=null),e.__k=e.__k&&e.__k.map(function(o){return qt(o,t,r)})),e}function Xt(e,t,r){return e&&r&&(e.__v=null,e.__k=e.__k&&e.__k.map(function(o){return Xt(o,t,r)}),e.__c&&e.__c.__P===t&&(e.__e&&r.appendChild(e.__e),e.__c.__e=!0,e.__c.__P=r)),e}function ie(){this.__u=0,this.o=null,this.__b=null}function Yt(e){var t=e.__.__c;return t&&t.__a&&t.__a(e)}function Jt(e){var t,r,o,n=null;function i(a){if(t||(t=e()).then(function(s){s&&(n=s.default||s),o=!0},function(s){r=s,o=!0}),r)throw r;if(!o)throw t;return n?R(n,a):null}return i.displayName="Lazy",i.__f=!0,i}function J(){this.i=null,this.l=null}function lo(e){return this.getChildContext=function(){return e.context},e.children}function uo(e){var t=this,r=e.h;if(t.componentWillUnmount=function(){O(null,t.v),t.v=null,t.h=null},t.h&&t.h!==r&&t.componentWillUnmount(),!t.v){for(var o=t.__v;o!==null&&!o.__m&&o.__!==null;)o=o.__;t.h=r,t.v={nodeType:1,parentNode:r,childNodes:[],__k:{__m:o.__m},contains:function(){return!0},insertBefore:function(n,i){this.childNodes.push(n),t.h.insertBefore(n,i)},removeChild:function(n){this.childNodes.splice(this.childNodes.indexOf(n)>>>1,1),t.h.removeChild(n)}}}O(R(lo,{context:t.context},e.__v),t.v)}function Zt(e,t){var r=R(uo,{__v:e,h:t});return r.containerInfo=t,r}function Qt(e,t,r){return t.__k==null&&(t.textContent=""),O(e,t),typeof r=="function"&&r(),e?e.__c:null}function er(e,t,r){return ze(e,t),typeof r=="function"&&r(),e?e.__c:null}function ho(){}function vo(){return this.cancelBubble}function go(){return this.defaultPrevented}function rr(e){return R.bind(null,e)}function ae(e){return!!e&&e.$$typeof===Kt}function or(e){return ae(e)&&e.type===w}function nr(e){return!!e&&!!e.displayName&&(typeof e.displayName=="string"||e.displayName instanceof String)&&e.displayName.startsWith("Memo(")}function ir(e){return ae(e)?Et.apply(null,arguments):e}function ar(e){return!!e.__k&&(O(null,e),!0)}function sr(e){return e&&(e.base||e.nodeType===1&&e)||null}var $e,Ot,ao,Dt,$t,so,It,Vt,Kt,co,fo,_o,po,mo,Lt,qe,xo,Ht,Wt,Gt,tr,yo,lr,ur,cr,fr,bo,G=fe(()=>{N();N();xe();xe();$e=W;(ye.prototype=new E).isPureReactComponent=!0,ye.prototype.shouldComponentUpdate=function(e,t){return Le(this.props,e)||Le(this.state,t)};Ot=m.__b;m.__b=function(e){e.type&&e.type.__f&&e.ref&&(e.props.ref=e.ref,e.ref=null),Ot&&Ot(e)};ao=typeof Symbol<"u"&&Symbol.for&&Symbol.for("react.forward_ref")||3911;Dt=function(e,t){return e==null?null:A(A(e).map(t))},$t={map:Dt,forEach:Dt,count:function(e){return e?A(e).length:0},only:function(e){var t=A(e);if(t.length!==1)throw"Children.only";return t[0]},toArray:A},so=m.__e;m.__e=function(e,t,r,o){if(e.then){for(var n,i=t;i=i.__;)if((n=i.__c)&&n.__c)return t.__e==null&&(t.__e=r.__e,t.__k=r.__k),n.__c(e,t)}so(e,t,r,o)};It=m.unmount;m.unmount=function(e){var t=e.__c;t&&t.__R&&t.__R(),t&&32&e.__u&&(e.type=null),It&&It(e)},(ie.prototype=new E).__c=function(e,t){var r=t.__c,o=this;o.o==null&&(o.o=[]),o.o.push(r);var n=Yt(o.__v),i=!1,a=function(){i||(i=!0,r.__R=null,n?n(s):s())};r.__R=a;var s=function(){if(!--o.__u){if(o.state.__a){var c=o.state.__a;o.__v.__k[0]=Xt(c,c.__c.__P,c.__c.__O)}var u;for(o.setState({__a:o.__b=null});u=o.o.pop();)u.forceUpdate()}};o.__u++||32&t.__u||o.setState({__a:o.__b=o.__v.__k[0]}),e.then(a,a)},ie.prototype.componentWillUnmount=function(){this.o=[]},ie.prototype.render=function(e,t){if(this.__b){if(this.__v.__k){var r=document.createElement("div"),o=this.__v.__k[0].__c;this.__v.__k[0]=qt(this.__b,r,o.__O=o.__P)}this.__b=null}var n=t.__a&&R(w,null,e.fallback);return n&&(n.__u&=-33),[R(w,null,t.__a?null:e.children),n]};Vt=function(e,t,r){if(++r[1]===r[0]&&e.l.delete(t),e.props.revealOrder&&(e.props.revealOrder[0]!=="t"||!e.l.size))for(r=e.i;r;){for(;r.length>3;)r.pop()();if(r[1]<r[0])break;e.i=r=r[2]}};(J.prototype=new E).__a=function(e){var t=this,r=Yt(t.__v),o=t.l.get(e);return o[0]++,function(n){var i=function(){t.props.revealOrder?(o.push(n),Vt(t,e,o)):n()};r?r(i):i()}},J.prototype.render=function(e){this.i=null,this.l=new Map;var t=A(e.children);e.revealOrder&&e.revealOrder[0]==="b"&&t.reverse();for(var r=t.length;r--;)this.l.set(t[r],this.i=[1,0,this.i]);return e.children},J.prototype.componentDidUpdate=J.prototype.componentDidMount=function(){var e=this;this.l.forEach(function(t,r){Vt(e,r,t)})};Kt=typeof Symbol<"u"&&Symbol.for&&Symbol.for("react.element")||60103,co=/^(?:accent|alignment|arabic|baseline|cap|clip(?!PathU)|color|dominant|fill|flood|font|glyph(?!R)|horiz|image(!S)|letter|lighting|marker(?!H|W|U)|overline|paint|pointer|shape|stop|strikethrough|stroke|text(?!L)|transform|underline|unicode|units|v|vector|vert|word|writing|x(?!C))[A-Z]/,fo=/^on(Ani|Tra|Tou|BeforeInp|Compo)/,_o=/[A-Z0-9]/g,po=typeof document<"u",mo=function(e){return(typeof Symbol<"u"&&typeof Symbol()=="symbol"?/fil|che|rad/:/fil|che|ra/).test(e)};E.prototype.isReactComponent={},["componentWillMount","componentWillReceiveProps","componentWillUpdate"].forEach(function(e){Object.defineProperty(E.prototype,e,{configurable:!0,get:function(){return this["UNSAFE_"+e]},set:function(t){Object.defineProperty(this,e,{configurable:!0,writable:!0,value:t})}})});Lt=m.event;m.event=function(e){return Lt&&(e=Lt(e)),e.persist=ho,e.isPropagationStopped=vo,e.isDefaultPrevented=go,e.nativeEvent=e};xo={enumerable:!1,configurable:!0,get:function(){return this.class}},Ht=m.vnode;m.vnode=function(e){typeof e.type=="string"&&(function(t){var r=t.props,o=t.type,n={},i=o.indexOf("-")===-1;for(var a in r){var s=r[a];if(!(a==="value"&&"defaultValue"in r&&s==null||po&&a==="children"&&o==="noscript"||a==="class"||a==="className")){var c=a.toLowerCase();a==="defaultValue"&&"value"in r&&r.value==null?a="value":a==="download"&&s===!0?s="":c==="translate"&&s==="no"?s=!1:c[0]==="o"&&c[1]==="n"?c==="ondoubleclick"?a="ondblclick":c!=="onchange"||o!=="input"&&o!=="textarea"||mo(r.type)?c==="onfocus"?a="onfocusin":c==="onblur"?a="onfocusout":fo.test(a)&&(a=c):c=a="oninput":i&&co.test(a)?a=a.replace(_o,"-$&").toLowerCase():s===null&&(s=void 0),c==="oninput"&&n[a=c]&&(a="oninputCapture"),n[a]=s}}o=="select"&&n.multiple&&Array.isArray(n.value)&&(n.value=A(r.children).forEach(function(u){u.props.selected=n.value.indexOf(u.props.value)!=-1})),o=="select"&&n.defaultValue!=null&&(n.value=A(r.children).forEach(function(u){u.props.selected=n.multiple?n.defaultValue.indexOf(u.props.value)!=-1:n.defaultValue==u.props.value})),r.class&&!r.className?(n.class=r.class,Object.defineProperty(n,"className",xo)):(r.className&&!r.class||r.class&&r.className)&&(n.class=n.className=r.className),t.props=n})(e),e.$$typeof=Kt,Ht&&Ht(e)};Wt=m.__r;m.__r=function(e){Wt&&Wt(e),qe=e.__c};Gt=m.diffed;m.diffed=function(e){Gt&&Gt(e);var t=e.props,r=e.__e;r!=null&&e.type==="textarea"&&"value"in t&&t.value!==r.value&&(r.value=t.value==null?"":t.value),qe=null};tr={ReactCurrentDispatcher:{current:{readContext:function(e){return qe.__n[e.__c].props.value},useCallback:D,useContext:Y,useDebugValue:ve,useDeferredValue:Ge,useEffect:M,useId:ge,useImperativeHandle:de,useInsertionEffect:$e,useLayoutEffect:W,useMemo:k,useReducer:ne,useRef:B,useState:T,useSyncExternalStore:He,useTransition:je}}},yo="18.3.1";lr=function(e,t){return e(t)},ur=function(e,t){return e(t)},cr=w,fr=ae,bo={useState:T,useId:ge,useReducer:ne,useEffect:M,useLayoutEffect:W,useInsertionEffect:$e,useTransition:je,useDeferredValue:Ge,useSyncExternalStore:He,startTransition:We,useRef:B,useImperativeHandle:de,useMemo:k,useCallback:D,useContext:Y,useDebugValue:ve,version:"18.3.1",Children:$t,render:Qt,hydrate:er,unmountComponentAtNode:ar,createPortal:Zt,createElement:R,createContext:q,createFactory:rr,cloneElement:ir,createRef:me,Fragment:w,isValidElement:ae,isElement:fr,isFragment:or,isMemo:nr,findDOMNode:sr,Component:E,PureComponent:ye,memo:be,forwardRef:Se,flushSync:ur,unstable_batchedUpdates:lr,StrictMode:cr,Suspense:ie,SuspenseList:J,lazy:Jt,__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED:tr}});var Sr={};st(Sr,{Fragment:()=>w,jsx:()=>le,jsxAttr:()=>zo,jsxDEV:()=>le,jsxEscape:()=>br,jsxTemplate:()=>ko,jsxs:()=>le});function Qe(e){if(e.length===0||Uo.test(e)===!1)return e;for(var t=0,r=0,o="",n="";r<e.length;r++){switch(e.charCodeAt(r)){case 34:n="&quot;";break;case 38:n="&amp;";break;case 60:n="&lt;";break;default:continue}r!==t&&(o+=e.slice(t,r)),o+=n,t=r+1}return r!==t&&(o+=e.slice(t,r)),o}function le(e,t,r,o,n,i){t||(t={});var a,s,c=t;if("ref"in c)for(s in c={},t)s=="ref"?a=t[s]:c[s]=t[s];var u={type:e,props:c,key:r,ref:a,__k:null,__:null,__b:0,__e:null,__c:null,constructor:void 0,__v:--To,__i:-1,__u:0,__source:n,__self:i};if(typeof e=="function"&&(a=e.defaultProps))for(s in a)c[s]===void 0&&(c[s]=a[s]);return m.vnode&&m.vnode(u),u}function ko(e){var t=le(w,{tpl:e,exprs:[].slice.call(arguments,1)});return t.key=t.__v,t}function zo(e,t){if(m.attr){var r=m.attr(e,t);if(typeof r=="string")return r}if(t=(function(c){return c!==null&&typeof c=="object"&&typeof c.valueOf=="function"?c.valueOf():c})(t),e==="ref"||e==="key")return"";if(e==="style"&&typeof t=="object"){var o="";for(var n in t){var i=t[n];if(i!=null&&i!==""){var a=n[0]=="-"?n:yr[n]||(yr[n]=n.replace(No,"-$&").toLowerCase()),s=";";typeof i!="number"||a.startsWith("--")||Ao.test(a)||(s="px;"),o=o+a+":"+i+s}}return e+'="'+Qe(o)+'"'}return t==null||t===!1||typeof t=="function"||typeof t=="object"?"":t===!0?e:e+'="'+Qe(""+t)+'"'}function br(e){if(e==null||typeof e=="boolean"||typeof e=="function")return null;if(typeof e=="object"){if(e.constructor===void 0)return e;if(Bo(e)){for(var t=0;t<e.length;t++)e[t]=br(e[t]);return e}}return Qe(""+e)}var Uo,Ao,To,Bo,yr,No,Ce=fe(()=>{N();N();Uo=/["&<]/;Ao=/acit|ex(?:s|g|n|p|$)|rph|grid|ows|mnc|ntw|ine[ch]|zoo|^ord|itera/i,To=0,Bo=Array.isArray;yr={},No=/[A-Z]/g});var et=Jr((hn,Rr)=>{G();Rr.exports=(Ce(),ct(Sr))});G();var _r=`#version 300 es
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
}`;var pr=1920*1080*4,se=class{parentElement;canvasElement;gl;program=null;uniformLocations={};fragmentShader;rafId=null;lastRenderTime=0;currentFrame=0;speed=0;currentSpeed=0;providedUniforms;mipmaps=[];hasBeenDisposed=!1;resolutionChanged=!0;textures=new Map;minPixelRatio;maxPixelCount;isSafari=wo();uniformCache={};textureUnitMap=new Map;ownerDocument;constructor(t,r,o,n,i=0,a=0,s=2,c=pr,u=[]){if(t?.nodeType===1)this.parentElement=t;else throw new Error("Paper Shaders: parent element must be an HTMLElement");if(this.ownerDocument=t.ownerDocument,!this.ownerDocument.querySelector("style[data-paper-shader]")){let p=this.ownerDocument.createElement("style");p.innerHTML=Ro,p.setAttribute("data-paper-shader",""),this.ownerDocument.head.prepend(p)}let f=this.ownerDocument.createElement("canvas");this.canvasElement=f,this.parentElement.prepend(f),this.fragmentShader=r,this.providedUniforms=o,this.mipmaps=u,this.currentFrame=a,this.minPixelRatio=s,this.maxPixelCount=c;let l=f.getContext("webgl2",{antialias:!1,depth:!1,stencil:!1,...n});if(!l)throw new Error("Paper Shaders: WebGL is not supported in this browser");this.gl=l,this.gl.pixelStorei(this.gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!0),this.initProgram(),this.setupPositionAttribute(),this.setupUniforms(),this.setUniformValues(this.providedUniforms),this.setupResizeObserver(),visualViewport?.addEventListener("resize",this.handleVisualViewportChange),this.setupIntersectionObserver(),this.setSpeed(i),this.parentElement.setAttribute("data-paper-shader",""),this.parentElement.paperShaderMount=this,this.ownerDocument.addEventListener("visibilitychange",this.handleDocumentVisibilityChange)}initProgram=()=>{let t=So(this.gl,_r,this.fragmentShader);t&&(this.program=t,this.gl.useProgram(t))};setupPositionAttribute=()=>{let t=this.gl.getAttribLocation(this.program,"a_position"),r=this.gl.createBuffer();this.gl.bindBuffer(this.gl.ARRAY_BUFFER,r);let o=[-1,-1,1,-1,-1,1,-1,1,1,-1,1,1];this.gl.bufferData(this.gl.ARRAY_BUFFER,new Float32Array(o),this.gl.STATIC_DRAW),this.gl.enableVertexAttribArray(t),this.gl.vertexAttribPointer(t,2,this.gl.FLOAT,!1,0,0)};setupUniforms=()=>{let t={u_time:this.gl.getUniformLocation(this.program,"u_time"),u_pixelRatio:this.gl.getUniformLocation(this.program,"u_pixelRatio"),u_resolution:this.gl.getUniformLocation(this.program,"u_resolution")};Object.entries(this.providedUniforms).forEach(([r,o])=>{if(t[r]=this.gl.getUniformLocation(this.program,r),o instanceof HTMLImageElement){let n=`${r}AspectRatio`;t[n]=this.gl.getUniformLocation(this.program,n)}}),this.uniformLocations=t};renderScale=1;parentWidth=0;parentHeight=0;parentDevicePixelWidth=0;parentDevicePixelHeight=0;devicePixelsSupported=!1;intersectionObserver=null;isInViewport=!0;resizeObserver=null;setupResizeObserver=()=>{this.resizeObserver=new ResizeObserver(([t])=>{if(t?.borderBoxSize[0]){let r=t.devicePixelContentBoxSize?.[0];r!==void 0&&(this.devicePixelsSupported=!0,this.parentDevicePixelWidth=r.inlineSize,this.parentDevicePixelHeight=r.blockSize),this.parentWidth=t.borderBoxSize[0].inlineSize,this.parentHeight=t.borderBoxSize[0].blockSize}this.handleResize()}),this.resizeObserver.observe(this.canvasElement)};setupIntersectionObserver=()=>{let t=this.ownerDocument.defaultView;t?.IntersectionObserver&&(this.intersectionObserver=new t.IntersectionObserver(([r])=>{this.isInViewport=r?.isIntersecting??!0,this.updateCurrentSpeed()}),this.intersectionObserver.observe(this.parentElement))};handleVisualViewportChange=()=>{this.resizeObserver?.disconnect(),this.setupResizeObserver()};handleResize=()=>{let t=0,r=0,o=Math.max(1,window.devicePixelRatio),n=visualViewport?.scale??1;if(this.devicePixelsSupported){let f=Math.max(1,this.minPixelRatio/o);t=this.parentDevicePixelWidth*f*n,r=this.parentDevicePixelHeight*f*n}else{let f=Math.max(o,this.minPixelRatio)*n;if(this.isSafari){let l=Co(this.ownerDocument);f*=Math.max(1,l)}t=Math.round(this.parentWidth)*f,r=Math.round(this.parentHeight)*f}let i=Math.sqrt(this.maxPixelCount)/Math.sqrt(t*r),a=Math.min(1,i),s=Math.round(t*a),c=Math.round(r*a),u=s/Math.round(this.parentWidth);(this.canvasElement.width!==s||this.canvasElement.height!==c||this.renderScale!==u)&&(this.renderScale=u,this.canvasElement.width=s,this.canvasElement.height=c,this.resolutionChanged=!0,this.gl.viewport(0,0,this.gl.canvas.width,this.gl.canvas.height),this.render(performance.now()))};render=t=>{if(this.hasBeenDisposed)return;if(this.program===null){console.warn("Tried to render before program or gl was initialized");return}let r=t-this.lastRenderTime;this.lastRenderTime=t,this.currentSpeed!==0&&(this.currentFrame+=r*this.currentSpeed),this.gl.clear(this.gl.COLOR_BUFFER_BIT),this.gl.uniform1f(this.uniformLocations.u_time,this.currentFrame*.001),this.resolutionChanged&&(this.gl.uniform2f(this.uniformLocations.u_resolution,this.gl.canvas.width,this.gl.canvas.height),this.gl.uniform1f(this.uniformLocations.u_pixelRatio,this.renderScale),this.resolutionChanged=!1),this.gl.drawArrays(this.gl.TRIANGLES,0,6),this.currentSpeed!==0?this.requestRender():this.rafId=null};requestRender=()=>{this.rafId!==null&&cancelAnimationFrame(this.rafId),this.rafId=requestAnimationFrame(this.render)};setTextureUniform=(t,r)=>{if(!r.complete||r.naturalWidth===0)throw new Error(`Paper Shaders: image for uniform ${t} must be fully loaded`);let{texture:o,textureUnit:n}=this.createTexture(t);this.gl.texImage2D(this.gl.TEXTURE_2D,0,this.gl.RGBA,this.gl.RGBA,this.gl.UNSIGNED_BYTE,r),this.mipmaps.includes(t)&&(this.gl.generateMipmap(this.gl.TEXTURE_2D),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MIN_FILTER,this.gl.LINEAR_MIPMAP_LINEAR));let i=this.gl.getError();if(i!==this.gl.NO_ERROR||o===null){console.error("Paper Shaders: WebGL error when uploading texture:",i);return}this.textures.set(t,o);let a=this.uniformLocations[t];if(a){this.gl.uniform1i(a,n);let s=`${t}AspectRatio`,c=this.uniformLocations[s];if(c){let u=r.naturalWidth/r.naturalHeight;this.gl.uniform1f(c,u)}}};createTexture=t=>{let r=this.textures.get(t);r&&this.gl.deleteTexture(r),this.textureUnitMap.has(t)||this.textureUnitMap.set(t,this.textureUnitMap.size);let o=this.textureUnitMap.get(t);this.gl.activeTexture(this.gl.TEXTURE0+o);let n=this.gl.createTexture();return this.gl.bindTexture(this.gl.TEXTURE_2D,n),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_WRAP_S,this.gl.CLAMP_TO_EDGE),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_WRAP_T,this.gl.CLAMP_TO_EDGE),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MIN_FILTER,this.gl.LINEAR),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MAG_FILTER,this.gl.LINEAR),{texture:n,textureUnit:o}};areUniformValuesEqual=(t,r)=>t===r?!0:Array.isArray(t)&&Array.isArray(r)&&t.length===r.length?t.every((o,n)=>this.areUniformValuesEqual(o,r[n])):!1;setUniformValues=t=>{Object.entries(t).forEach(([r,o])=>{let n=o;if(o instanceof HTMLImageElement&&(n=`${o.src.slice(0,200)}|${o.naturalWidth}x${o.naturalHeight}`),this.areUniformValuesEqual(this.uniformCache[r],n))return;this.uniformCache[r]=n;let i=this.uniformLocations[r];if(!i){console.warn(`Uniform location for ${r} not found`);return}if(o instanceof HTMLImageElement)this.setTextureUniform(r,o);else if(Array.isArray(o)){let a=null,s=null;if(o[0]!==void 0&&Array.isArray(o[0])){let c=o[0].length;if(o.every(u=>u.length===c))a=o.flat(),s=c;else{console.warn(`All child arrays must be the same length for ${r}`);return}}else a=o,s=a.length;switch(s){case 2:this.gl.uniform2fv(i,a);break;case 3:this.gl.uniform3fv(i,a);break;case 4:this.gl.uniform4fv(i,a);break;case 9:this.gl.uniformMatrix3fv(i,!1,a);break;case 16:this.gl.uniformMatrix4fv(i,!1,a);break;default:console.warn(`Unsupported uniform array length: ${s}`)}}else typeof o=="number"?this.gl.uniform1f(i,o):typeof o=="boolean"?this.gl.uniform1i(i,o?1:0):console.warn(`Unsupported uniform type for ${r}: ${typeof o}`)})};getCurrentFrame=()=>this.currentFrame;setFrame=t=>{this.currentFrame=t,this.lastRenderTime=performance.now(),this.renderUnlessAnimating()};setSpeed=(t=1)=>{this.speed=t,this.updateCurrentSpeed()};updateCurrentSpeed=()=>{this.setCurrentSpeed(this.ownerDocument.hidden||!this.isInViewport?0:this.speed)};setCurrentSpeed=t=>{this.currentSpeed=t,this.rafId===null&&t!==0&&(this.lastRenderTime=performance.now(),this.rafId=requestAnimationFrame(this.render)),this.rafId!==null&&t===0&&(cancelAnimationFrame(this.rafId),this.rafId=null)};setMaxPixelCount=(t=pr)=>{this.maxPixelCount=t,this.handleResize()};setMinPixelRatio=(t=2)=>{this.minPixelRatio=t,this.handleResize()};setUniforms=t=>{this.setUniformValues(t),this.providedUniforms={...this.providedUniforms,...t},this.renderUnlessAnimating()};renderUnlessAnimating=()=>{this.rafId===null&&this.render(performance.now())};handleDocumentVisibilityChange=()=>{this.updateCurrentSpeed()};dispose=()=>{this.hasBeenDisposed=!0,this.rafId!==null&&(cancelAnimationFrame(this.rafId),this.rafId=null),this.gl&&this.program&&(this.textures.forEach(t=>{this.gl.deleteTexture(t)}),this.textures.clear(),this.gl.deleteProgram(this.program),this.program=null,this.gl.bindBuffer(this.gl.ARRAY_BUFFER,null),this.gl.bindBuffer(this.gl.ELEMENT_ARRAY_BUFFER,null),this.gl.bindRenderbuffer(this.gl.RENDERBUFFER,null),this.gl.bindFramebuffer(this.gl.FRAMEBUFFER,null),this.gl.getError()),this.gl.getExtension("WEBGL_lose_context")?.loseContext(),this.resizeObserver&&(this.resizeObserver.disconnect(),this.resizeObserver=null),this.intersectionObserver&&(this.intersectionObserver.disconnect(),this.intersectionObserver=null),visualViewport?.removeEventListener("resize",this.handleVisualViewportChange),this.ownerDocument.removeEventListener("visibilitychange",this.handleDocumentVisibilityChange),this.uniformLocations={},this.canvasElement.remove(),delete this.parentElement.paperShaderMount}};function mr(e,t,r){let o=e.createShader(t);return o?(e.shaderSource(o,r),e.compileShader(o),e.getShaderParameter(o,e.COMPILE_STATUS)?o:(console.error("An error occurred compiling the shaders: "+e.getShaderInfoLog(o)),e.deleteShader(o),null)):null}function So(e,t,r){let o=e.getShaderPrecisionFormat(e.FRAGMENT_SHADER,e.MEDIUM_FLOAT),n=o?o.precision:null;n&&n<23&&(t=t.replace(/precision\s+(lowp|mediump)\s+float;/g,"precision highp float;"),r=r.replace(/precision\s+(lowp|mediump)\s+float/g,"precision highp float").replace(/\b(uniform|varying|attribute)\s+(lowp|mediump)\s+(\w+)/g,"$1 highp $3"));let i=mr(e,e.VERTEX_SHADER,t),a=mr(e,e.FRAGMENT_SHADER,r);if(!i||!a)return null;let s=e.createProgram();return s?(e.attachShader(s,i),e.attachShader(s,a),e.linkProgram(s),e.getProgramParameter(s,e.LINK_STATUS)?(e.detachShader(s,i),e.detachShader(s,a),e.deleteShader(i),e.deleteShader(a),s):(console.error("Unable to initialize the shader program: "+e.getProgramInfoLog(s)),e.deleteProgram(s),e.deleteShader(i),e.deleteShader(a),null)):null}var Ro=`@layer paper-shaders {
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
}`;function wo(){let e=navigator.userAgent.toLowerCase();return e.includes("safari")&&!e.includes("chrome")&&!e.includes("android")}function Co(e){let t=visualViewport?.scale??1,r=visualViewport?.width??window.innerWidth,o=window.innerWidth-e.documentElement.clientWidth,n=t*r+o,i=outerWidth/n,a=Math.round(100*i);return a%5===0?a/100:a===33?1/3:a===67?2/3:a===133?4/3:i}var Z={fit:"none",scale:1,rotation:0,offsetX:0,offsetY:0,originX:.5,originY:.5,worldWidth:0,worldHeight:0},Ye={none:0,contain:1,cover:2};var hr=`
#define TWO_PI 6.28318530718
#define PI 3.14159265358979323846
`;var dr=`
  float hash11(float p) {
    p = fract(p * 0.3183099) + 0.1;
    p *= p + 19.19;
    return fract(p * p);
  }
`,vr=`
  float hash21(vec2 p) {
    p = fract(p * vec2(0.3183099, 0.3678794)) + 0.1;
    p += dot(p, p + 19.19);
    return fract(p.x * p.y);
  }
`;var gr=`
  color += 1. / 256. * (fract(sin(dot(.014 * gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453123) - .5);
`;var Je=`#version 300 es
precision mediump float;

uniform float u_time;

uniform vec4 u_colorFront;
uniform vec4 u_colorBack;
uniform float u_proportion;
uniform float u_softness;
uniform float u_octaveCount;
uniform float u_persistence;
uniform float u_lacunarity;

in vec2 v_patternUV;

out vec4 fragColor;

${hr}
${dr}
${vr}

float hash31(vec3 p) {
  p = fract(p * 0.3183099) + 0.1;
  p += dot(p, p.yzx + 19.19);
  return fract(p.x * (p.y + p.z));
}

vec3 gradientPredefined(float hash) {
  int idx = int(hash * 12.0) % 12;

  if (idx == 0) return vec3(1, 1, 0);
  if (idx == 1) return vec3(-1, 1, 0);
  if (idx == 2) return vec3(1, -1, 0);
  if (idx == 3) return vec3(-1, -1, 0);
  if (idx == 4) return vec3(1, 0, 1);
  if (idx == 5) return vec3(-1, 0, 1);
  if (idx == 6) return vec3(1, 0, -1);
  if (idx == 7) return vec3(-1, 0, -1);
  if (idx == 8) return vec3(0, 1, 1);
  if (idx == 9) return vec3(0, -1, 1);
  if (idx == 10) return vec3(0, 1, -1);
  return vec3(0, -1, -1);// idx == 11
}

float interpolateSafe(float v000, float v001, float v010, float v011,
float v100, float v101, float v110, float v111, vec3 t) {
  t = clamp(t, 0.0, 1.0);

  float v00 = mix(v000, v100, t.x);
  float v01 = mix(v001, v101, t.x);
  float v10 = mix(v010, v110, t.x);
  float v11 = mix(v011, v111, t.x);

  float v0 = mix(v00, v10, t.y);
  float v1 = mix(v01, v11, t.y);

  return mix(v0, v1, t.z);
}

vec3 fade(vec3 t) {
  return t * t * t * (t * (t * 6.0 - 15.0) + 10.0);
}

float perlinNoise(vec3 position, float seed) {
  position += vec3(seed * 127.1, seed * 311.7, seed * 74.7);

  vec3 i = floor(position);
  vec3 f = fract(position);
  float h000 = hash31(i);
  float h001 = hash31(i + vec3(0, 0, 1));
  float h010 = hash31(i + vec3(0, 1, 0));
  float h011 = hash31(i + vec3(0, 1, 1));
  float h100 = hash31(i + vec3(1, 0, 0));
  float h101 = hash31(i + vec3(1, 0, 1));
  float h110 = hash31(i + vec3(1, 1, 0));
  float h111 = hash31(i + vec3(1, 1, 1));
  vec3 g000 = gradientPredefined(h000);
  vec3 g001 = gradientPredefined(h001);
  vec3 g010 = gradientPredefined(h010);
  vec3 g011 = gradientPredefined(h011);
  vec3 g100 = gradientPredefined(h100);
  vec3 g101 = gradientPredefined(h101);
  vec3 g110 = gradientPredefined(h110);
  vec3 g111 = gradientPredefined(h111);
  float v000 = dot(g000, f - vec3(0, 0, 0));
  float v001 = dot(g001, f - vec3(0, 0, 1));
  float v010 = dot(g010, f - vec3(0, 1, 0));
  float v011 = dot(g011, f - vec3(0, 1, 1));
  float v100 = dot(g100, f - vec3(1, 0, 0));
  float v101 = dot(g101, f - vec3(1, 0, 1));
  float v110 = dot(g110, f - vec3(1, 1, 0));
  float v111 = dot(g111, f - vec3(1, 1, 1));

  vec3 u = fade(f);
  return interpolateSafe(v000, v001, v010, v011, v100, v101, v110, v111, u);
}

float p_noise(vec3 position, int octaveCount, float persistence, float lacunarity) {
  float value = 0.0;
  float amplitude = 1.0;
  float frequency = 10.0;
  octaveCount = clamp(octaveCount, 1, 8);

  for (int i = 0; i < octaveCount; i++) {
    float seed = float(i) * 0.7319;
    value += perlinNoise(position * frequency, seed) * amplitude;
    amplitude *= persistence;
    frequency *= lacunarity;
  }
  return value;
}

float get_max_amp(float persistence, float octaveCount) {
  persistence = clamp(persistence * 0.999, 0.0, 0.999);
  octaveCount = clamp(octaveCount, 1.0, 8.0);

  return (1.0 - pow(persistence, octaveCount)) / max(1e-4, (1.0 - persistence));
}

void main() {
  vec2 uv = v_patternUV;
  uv *= .5;

  float t = .2 * u_time;

  vec3 p = vec3(uv, t);

  float octCount = floor(u_octaveCount);
  float noise = p_noise(p, int(octCount), u_persistence, u_lacunarity);

  float max_amp = get_max_amp(u_persistence, octCount);
  float noise_normalized = clamp((noise + max_amp) / max(1e-4, (2. * max_amp)) + (u_proportion - .5), 0.0, 1.0);
  float sharpness = max(u_softness, 0.);
  float smooth_w = 0.5 * max(fwidth(noise_normalized), 0.001);
  float res = smoothstep(
  .5 - .5 * sharpness - smooth_w,
  .5 + .5 * sharpness + smooth_w,
  noise_normalized
  );

  vec3 fgColor = u_colorFront.rgb * u_colorFront.a;
  float fgOpacity = u_colorFront.a;
  vec3 bgColor = u_colorBack.rgb * u_colorBack.a;
  float bgOpacity = u_colorBack.a;

  vec3 color = fgColor * res;
  float opacity = fgOpacity * res;

  color += bgColor * (1. - opacity);
  opacity += bgOpacity * (1. - opacity);

  ${gr}

  fragColor = vec4(color, opacity);
}
`;function we(e){if(Array.isArray(e))return e.length===4?e:e.length===3?[...e,1]:K;if(typeof e!="string")return K;let t,r,o,n=1;if(e.startsWith("#"))[t,r,o,n]=Eo(e);else if(e.startsWith("rgb")){let i=Po(e);if(i===null)return K;[t,r,o,n]=i}else if(e.startsWith("hsl")){let i=Mo(e);if(i===null)return K;[t,r,o,n]=Fo(i)}else return console.error("Unsupported color format",e),K;return[Re(t,0,1),Re(r,0,1),Re(o,0,1),Re(n,0,1)]}function Eo(e){if(e=e.replace(/^#/,""),(e.length===3||e.length===4)&&(e=e.split("").map(i=>i+i).join("")),e.length===6&&(e=e+"ff"),!/^[0-9a-f]{8}$/i.test(e))return console.warn("Invalid hex color"),K;let t=parseInt(e.slice(0,2),16)/255,r=parseInt(e.slice(2,4),16)/255,o=parseInt(e.slice(4,6),16)/255,n=parseInt(e.slice(6,8),16)/255;return[t,r,o,n]}function Po(e){let t=e.match(/^rgba?\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([0-9.]+))?\s*\)$/i);return t?[parseInt(t[1]??"0")/255,parseInt(t[2]??"0")/255,parseInt(t[3]??"0")/255,t[4]===void 0?1:parseFloat(t[4])]:null}function Mo(e){let t=e.match(/^hsla?\s*\(\s*(\d+)\s*,\s*(\d+)%\s*,\s*(\d+)%\s*(?:,\s*([0-9.]+))?\s*\)$/i);return t?[parseInt(t[1]??"0"),parseInt(t[2]??"0"),parseInt(t[3]??"0"),t[4]===void 0?1:parseFloat(t[4])]:null}function Fo(e){let[t,r,o,n]=e,i=t/360,a=r/100,s=o/100,c,u,f;if(r===0)c=u=f=s;else{let l=(d,b,v)=>(v<0&&(v+=1),v>1&&(v-=1),v<.16666666666666666?d+(b-d)*6*v:v<.5?b:v<.6666666666666666?d+(b-d)*(.6666666666666666-v)*6:d),p=s<.5?s*(1+a):s+a-s*a,_=2*s-p;c=l(_,p,i+1/3),u=l(_,p,i),f=l(_,p,i-1/3)}return[c,u,f,n]}var Re=(e,t,r)=>Math.min(Math.max(e,t),r),K=[.5,.5,.5,1];var Ze="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==";G();function xr(e){let t=B(void 0),r=D(o=>{let n=e.map(i=>{if(i!=null){if(typeof i=="function"){let a=i,s=a(o);return typeof s=="function"?s:()=>{a(null)}}return i.current=o,()=>{i.current=null}}});return()=>{n.forEach(i=>i?.())}},e);return k(()=>e.every(o=>o==null)?null:o=>{t.current&&(t.current(),t.current=void 0),o!=null&&(t.current=r(o))},e)}function Ke(e){if(e.naturalWidth<1024&&e.naturalHeight<1024){if(e.naturalWidth<1||e.naturalHeight<1)return;let t=e.naturalWidth/e.naturalHeight;e.width=Math.round(t>1?1024*t:1024),e.height=Math.round(t>1?1024:1024/t)}}var Cr=ut(et(),1);async function wr(e){let t={},r=[],o=i=>{try{return i.startsWith("/")||new URL(i),!0}catch{return!1}},n=i=>{try{return i.startsWith("/")?!1:new URL(i,window.location.origin).origin!==window.location.origin}catch{return!1}};return Object.entries(e).forEach(([i,a])=>{if(typeof a=="string"){let s=a||Ze;if(!o(s)){console.warn(`Uniform "${i}" has invalid URL "${s}". Skipping image loading.`);return}let c=new Promise((u,f)=>{let l=new Image;n(s)&&(l.crossOrigin="anonymous"),l.onload=()=>{Ke(l),t[i]=l,u()},l.onerror=()=>{console.error(`Could not set uniforms. Failed to load image at ${s}`),f()},l.src=s});r.push(c)}else if(a instanceof HTMLImageElement){let s=a.decode().then(()=>{Ke(a),t[i]=a});r.push(s)}else t[i]=a}),await Promise.all(r),t}var tt=Se(function({fragmentShader:t,uniforms:r,webGlContextAttributes:o,speed:n=0,frame:i=0,width:a,height:s,minPixelRatio:c,maxPixelCount:u,mipmaps:f,style:l,...p},_){let[d,b]=T(!1),v=B(null),h=B(null),g=B(o);M(()=>((async()=>{let I=await wr(r);v.current&&!h.current&&(h.current=new se(v.current,t,I,g.current,n,i,c,u,f),b(!0))})(),()=>{h.current?.dispose(),h.current=null}),[t]),M(()=>{let C=!1;return(async()=>{let V=await wr(r);C||h.current?.setUniforms(V)})(),()=>{C=!0}},[r,d]),M(()=>{h.current?.setSpeed(n)},[n,d]),M(()=>{h.current?.setMaxPixelCount(u)},[u,d]),M(()=>{h.current?.setMinPixelRatio(c)},[c,d]),M(()=>{h.current?.setFrame(i)},[i,d]);let P=xr([v,_]);return(0,Cr.jsx)("div",{ref:P,style:a!==void 0||s!==void 0?{width:typeof a=="string"&&isNaN(+a)===!1?+a:a,height:typeof s=="string"&&isNaN(+s)===!1?+s:s,...l}:l,...p})});tt.displayName="ShaderMount";function Er(e,t){if(Object.keys(e).length!==Object.keys(t).length)return!1;for(let r in e){if(r==="colors"){let o=Array.isArray(e.colors),n=Array.isArray(t.colors);if(!o||!n){if(Object.is(e.colors,t.colors)===!1)return!1;continue}if(e.colors?.length!==t.colors?.length||!e.colors?.every((i,a)=>i===t.colors?.[a]))return!1;continue}if(Object.is(e[r],t[r])===!1)return!1}return!0}G();var Pr=ut(et(),1),S={name:"Default",params:{...Z,speed:.5,frame:0,colorBack:"#632ad5",colorFront:"#fccff7",proportion:.35,softness:.1,octaveCount:1,persistence:1,lacunarity:1.5}},En={name:"Nintendo Water",params:{...Z,scale:1/.2,speed:.4,frame:0,colorBack:"#2d69d4",colorFront:"#d1eefc",proportion:.42,softness:0,octaveCount:2,persistence:.55,lacunarity:1.8}},Pn={name:"Moss",params:{...Z,scale:1/.15,speed:.02,frame:0,colorBack:"#05ff4a",colorFront:"#262626",proportion:.65,softness:.35,octaveCount:6,persistence:1,lacunarity:2.55}},Mn={name:"Worms",params:{...Z,scale:.9,speed:0,frame:0,colorBack:"#ffffff00",colorFront:"#595959",proportion:.5,softness:0,octaveCount:1,persistence:1,lacunarity:1.5}};var rt=be(function({speed:t=S.params.speed,frame:r=S.params.frame,colorFront:o=S.params.colorFront,colorBack:n=S.params.colorBack,proportion:i=S.params.proportion,softness:a=S.params.softness,octaveCount:s=S.params.octaveCount,persistence:c=S.params.persistence,lacunarity:u,fit:f=S.params.fit,worldWidth:l=S.params.worldWidth,worldHeight:p=S.params.worldHeight,scale:_=S.params.scale,rotation:d=S.params.rotation,originX:b=S.params.originX,originY:v=S.params.originY,offsetX:h=S.params.offsetX,offsetY:g=S.params.offsetY,...P}){let C={u_colorBack:we(n),u_colorFront:we(o),u_proportion:i,u_softness:a??S.params.softness,u_octaveCount:s??S.params.octaveCount,u_persistence:c??S.params.persistence,u_lacunarity:u??S.params.lacunarity,u_fit:Ye[f],u_scale:_,u_rotation:d,u_offsetX:h,u_offsetY:g,u_originX:b,u_originY:v,u_worldWidth:l,u_worldHeight:p};return(0,Pr.jsx)(tt,{...P,speed:t,frame:r,fragmentShader:Je,uniforms:C})},Er);G();N();xe();N();var Fr=0,Ur=1;function Ar(e,t){Fr=e,Ur=t}var Tr=()=>Fr,Br=()=>({width:1920,height:1080,fps:30,durationInFrames:Ur});var Mr=(e,t,r)=>3*(1-e)**2*e*t+3*(1-e)*e**2*r+e**3,Ee={linear:e=>e,quad:e=>e**2,poly:e=>t=>t**e,back:(e=1.70158)=>t=>t*t*((e+1)*t-e),circle:e=>1-Math.sqrt(1-e*e),cubic:e=>e**3,sin:e=>1-Math.cos(e*Math.PI/2),exp:e=>e===0?0:2**(10*(e-1)),in:e=>e,out:e=>t=>1-e(1-t),inOut:e=>t=>t<.5?e(t*2)/2:1-e(2-t*2)/2,bezier:(e,t,r,o)=>n=>{let i=0,a=1;if(n<=0||n>=1)return n;for(let s=0;s<18;s+=1){let c=(i+a)/2;Mr(c,e,r)<n?i=c:a=c}return Mr((i+a)/2,t,o)}};var Oo=q(null),kr=1920,Nr=1080,zr=(e,t)=>{kr=e,Nr=t},Or=()=>Y(Oo)??Tr(),ot=()=>({...Br(),width:kr,height:Nr}),Dn={...Ee,ease:Ee.bezier(.42,0,1,1),bezierFn:Ee.bezier};var Dr=()=>0,Ir=e=>{};G();var nt=30;function Vr(){let{fps:e}=ot();return Or()*nt/e}function Lr(){let e=ot();return k(()=>({...e,fps:nt,durationInFrames:e.durationInFrames*nt/e.fps}),[e])}Ce();function Hr({speed:e=1,colorBack:t="#12121a",colorFront:r="#6a6a85",proportion:o=.35,softness:n=.1,className:i,...a}){let s=Vr(),{fps:c,width:u,height:f}=Lr(),[l]=T(()=>Dr("shader-perlin-noise")),p=D(_=>{_&&requestAnimationFrame(()=>requestAnimationFrame(()=>Ir(l)))},[l]);return le("div",{ref:p,className:i,style:{position:"absolute",inset:0},children:le(rt,{speed:0,frame:s/c*e*1e3,colorBack:t,colorFront:r,proportion:o,softness:n,fit:"cover",width:u,height:f,...a})})}N();var Do;function Wr(e){Do=typeof e=="string"?e:void 0}function it(e,t){if(Array.isArray(t)){if(!Array.isArray(e)||e.length!==t.length)throw Error("\u8BF7\u4FDD\u7559\u793A\u4F8B\u7684\u9879\u76EE\u6570\u91CF");return t.map((r,o)=>it(e[o],r))}if(t&&typeof t=="object"){if(!e||typeof e!="object"||Array.isArray(e))throw Error("\u8BF7\u8F93\u5165 JSON \u5BF9\u8C61");let r=e,o=t;if(Object.keys(r).some(n=>!Object.hasOwn(o,n)))throw Error("\u5B58\u5728\u672A\u77E5\u53C2\u6570");return Object.fromEntries(Object.entries(o).map(([n,i])=>[n,Object.hasOwn(r,n)?it(r[n],i):i]))}if(typeof e!=typeof t)throw Error("\u53C2\u6570\u7C7B\u578B\u4E0E\u793A\u4F8B\u4E0D\u540C");if(typeof e=="number"&&(!Number.isFinite(e)||Math.abs(e)>1e9))throw Error("\u6570\u503C\u8D85\u51FA\u652F\u6301\u8303\u56F4");if(typeof e=="string"&&(e.length>240||/\b(?:url\s*\(|https?:|data:|file:)/i.test(e)))throw Error("\u8BF7\u8F93\u5165\u4E0D\u542B\u5916\u90E8\u7D20\u6750\u94FE\u63A5\u7684\u77ED\u6587\u5B57");if(typeof t=="string"&&/^#[a-f0-9]{6}$/i.test(t)&&(typeof e!="string"||!/^#[a-f0-9]{6}$/i.test(e)))throw Error("\u989C\u8272\u8BF7\u7528\u516D\u4F4D\u5341\u516D\u8FDB\u5236");return e}function Gr(e){let t=document.querySelector("#remocn-host"),r=document.querySelector("#root"),o=t.parentElement.getBoundingClientRect(),n=t.dataset.shader==="true",i=n?Math.round(o.width):Number(t.dataset.width),a=n?Math.round(o.height):Number(t.dataset.height),s=Number(t.dataset.frames),c=Number(r.dataset.duration),u=window.__OC_VARS??{};t.style.width=i+"px",t.style.height=a+"px",t.style.transform="translate(-50%,-50%) scale("+Math.min(o.width/i,o.height/a)+")";let f=window.gsap.timeline({paused:!0});window.__timelines={root:f},u.bg==="transparent"&&r.classList.add("bg-transparent");try{let l=JSON.parse(document.querySelector("#remocn-default").textContent),p=it(typeof u.props=="string"?JSON.parse(u.props):u.props??{},l);if(n){if(!document.createElement("canvas").getContext("webgl2"))throw Error("\u6B64\u7248\u5F0F\u9700\u8981 WebGL 2");window.ODSeek=()=>new Promise(b=>requestAnimationFrame(()=>requestAnimationFrame(()=>b())))}Wr(p.shotCaption),zr(i,a);let _={value:0},d=()=>{Ar(Math.min(s-1,Math.round(_.value)),s),O(R(e,p),t)};d(),f.to(_,{value:s-1,duration:c,ease:"none",onUpdate:d})}catch(l){t.dataset.error=l.message,t.textContent="\u52A8\u6548\u6570\u636E\u6709\u8BEF\u3002"+t.dataset.error,f.set({},{},c)}}Gr(Hr);})();
